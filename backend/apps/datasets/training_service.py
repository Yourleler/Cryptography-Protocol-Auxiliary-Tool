"""
Embedding模型微调训练服务
使用sentence-transformers对密码学证明数据集进行微调，
提升检索增强生成(RAG)中的语义匹配精度。
"""
import os
import logging
import json
import time
from pathlib import Path
from django.conf import settings
from django.db import close_old_connections
from django.utils import timezone

# 国内无法直连 HuggingFace，使用镜像站
if not os.environ.get('HF_ENDPOINT'):
    os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

logger = logging.getLogger(__name__)

TRAINED_MODELS_DIR = Path(settings.BASE_DIR) / 'trained_models'


def _update_job(job_id, **fields):
    """安全更新训练任务字段"""
    close_old_connections()
    from .models import TrainingJob
    try:
        TrainingJob.objects.filter(pk=job_id).update(**fields)
    except Exception as e:
        logger.warning(f'[Training] 更新任务状态失败: {e}')


def _check_dependencies():
    """检查训练依赖是否已安装"""
    missing = []
    try:
        import torch
    except ImportError:
        missing.append('torch')
    try:
        import sentence_transformers
    except ImportError:
        missing.append('sentence-transformers')
    try:
        import datasets as _ds
    except ImportError:
        missing.append('datasets')
    try:
        import accelerate as _acc
    except ImportError:
        missing.append('accelerate')
    return missing


def run_embedding_training(job):
    """执行Embedding模型微调训练"""
    from .models import DatasetItem
    job_id = job.id

    # ── 0. 检查依赖 ──
    missing = _check_dependencies()
    if missing:
        msg = f'依赖缺失: {", ".join(missing)}。请运行 pip install {" ".join(missing)}'
        logger.error(f'[Training] {msg}')
        _update_job(job_id, status='failed', error_message=msg)
        return

    close_old_connections()
    _update_job(job_id, status='preparing', started_at=timezone.now())
    logger.info(f'[Training] Job#{job_id} 开始准备')

    # ── 1. 准备训练数据 ──
    items = list(DatasetItem.objects.filter(dataset=job.dataset).values(
        'instruction', 'input_context', 'output', 'category', 'title'
    ))
    _update_job(job_id, train_samples=len(items))
    logger.info(f'[Training] 准备数据: {len(items)} 条样本')

    if len(items) < 3:
        _update_job(job_id, status='failed', error_message='样本数太少，至少需要3条')
        return

    train_pairs = []
    for item in items:
        query = item['instruction']
        if item['input_context']:
            query += '\n' + item['input_context']
        positive = item['output']
        train_pairs.append((query, positive))

    # ── 2. 加载基座模型 ──
    _update_job(job_id, status='training', current_epoch=0,
                error_message='正在下载/加载基座模型...')
    logger.info(f'[Training] 加载基座模型: {job.base_model}')

    try:
        from sentence_transformers import SentenceTransformer, InputExample, losses
        from sentence_transformers.evaluation import EmbeddingSimilarityEvaluator
        from torch.utils.data import DataLoader
    except ImportError as e:
        _update_job(job_id, status='failed', error_message=f'导入失败: {e}')
        return

    try:
        model = SentenceTransformer(job.base_model)
    except Exception as e:
        logger.error(f'[Training] 模型加载失败: {e}', exc_info=True)
        _update_job(job_id, status='failed', error_message=f'模型加载失败: {e}')
        return

    _update_job(job_id, error_message='模型已加载，构建训练数据...')
    logger.info(f'[Training] 模型加载成功')

    # ── 3. 构建训练数据集 ──
    train_examples = []
    for query, positive in train_pairs:
        train_examples.append(InputExample(texts=[query, positive], label=1.0))
    for item in items:
        if item['title']:
            train_examples.append(InputExample(
                texts=[item['title'], item['output'][:500]], label=0.8
            ))

    train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=job.batch_size)
    train_loss = losses.CosineSimilarityLoss(model)

    # ── 4. 构建评估器 ──
    evaluator = None
    eval_pairs = train_pairs[:min(20, len(train_pairs))]
    if len(eval_pairs) >= 3:
        try:
            s1 = [p[0][:200] for p in eval_pairs]
            s2 = [p[1][:200] for p in eval_pairs]
            scores = [1.0] * len(eval_pairs)
            evaluator = EmbeddingSimilarityEvaluator(s1, s2, scores)
        except Exception as e:
            logger.warning(f'[Training] 评估器构建失败: {e}')

    # ── 5. 设置输出目录 ──
    output_dir = str(TRAINED_MODELS_DIR / f'job_{job_id}')
    os.makedirs(output_dir, exist_ok=True)

    # ── 6. 逐 epoch 训练（手动循环以更新进度） ──
    total_epochs = job.epochs
    logger.info(f'[Training] 开始训练: epochs={total_epochs}, bs={job.batch_size}, lr={job.learning_rate}')
    _update_job(job_id, error_message='')

    try:
        for epoch in range(total_epochs):
            epoch_start = time.time()
            _update_job(job_id, current_epoch=epoch, error_message=f'训练 epoch {epoch+1}/{total_epochs}...')
            logger.info(f'[Training] Epoch {epoch+1}/{total_epochs} 开始')

            model.fit(
                train_objectives=[(train_dataloader, train_loss)],
                epochs=1,
                warmup_steps=max(1, len(train_dataloader) // 10),
                evaluator=evaluator if epoch == total_epochs - 1 else None,
                evaluation_steps=0,
                output_path=output_dir if epoch == total_epochs - 1 else None,
                optimizer_params={'lr': job.learning_rate},
                show_progress_bar=False,
            )

            elapsed = round(time.time() - epoch_start, 1)
            logger.info(f'[Training] Epoch {epoch+1}/{total_epochs} 完成 ({elapsed}s)')

            # 每个 epoch 结束后更新 DB
            close_old_connections()
            _update_job(job_id, current_epoch=epoch + 1,
                        error_message=f'epoch {epoch+1}/{total_epochs} 完成 ({elapsed}s)')
    except Exception as e:
        logger.error(f'[Training] 训练过程异常: {e}', exc_info=True)
        _update_job(job_id, status='failed', error_message=f'训练异常: {e}')
        return

    # ── 7. 先标记完成（避免后续可选步骤卡住导致状态不更新）──
    close_old_connections()
    _update_job(job_id,
                status='completed',
                output_dir=output_dir,
                current_epoch=total_epochs,
                finished_at=timezone.now(),
                error_message='')
    logger.info(f'[Training] 训练完成，状态已更新')

    # ── 8. 保存模型 ──
    try:
        model.save(output_dir)
        logger.info(f'[Training] 模型已保存到 {output_dir}')
    except Exception as e:
        logger.warning(f'[Training] 模型保存失败: {e}')

    # ── 9. 评估最终分数（使用平均余弦相似度） ──
    final_score = 0.0
    try:
        import numpy as np
        eval_pairs = train_pairs[:min(20, len(train_pairs))]
        q_texts = [p[0][:300] for p in eval_pairs]
        a_texts = [p[1][:300] for p in eval_pairs]
        q_embs = model.encode(q_texts, normalize_embeddings=True)
        a_embs = model.encode(a_texts, normalize_embeddings=True)
        cos_sims = np.sum(q_embs * a_embs, axis=1)
        final_score = float(np.mean(cos_sims))
        if np.isnan(final_score):
            final_score = 0.0
        _update_job(job_id, eval_score=round(final_score, 4))
        logger.info(f'[Training] 平均余弦相似度: {final_score:.4f}')
    except Exception as e:
        logger.warning(f'[Training] 评估失败: {e}')

    # ── 10. 保存训练元数据 ──
    try:
        meta = {
            'job_id': job_id,
            'base_model': job.base_model,
            'dataset_id': job.dataset_id,
            'train_samples': len(items),
            'epochs': total_epochs,
            'eval_score': final_score,
            'categories': list(set(i['category'] for i in items)),
        }
        with open(os.path.join(output_dir, 'training_meta.json'), 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.warning(f'[Training] 元数据保存失败: {e}')

    # ── 11. 自动用微调模型重建RAG索引（后台，不阻塞） ──
    try:
        _rebuild_rag_with_finetuned(output_dir)
    except Exception as e:
        logger.warning(f'[Training] 自动重建RAG索引失败: {e}')


def _rebuild_rag_with_finetuned(model_dir):
    """用微调后的模型重建RAG索引"""
    try:
        from apps.proofs.rag_service import reload_embedding_model
        reload_embedding_model()
        logger.info(f'[Training] 嵌入模型已重新加载')
    except Exception as e:
        logger.warning(f'[Training] 重新加载嵌入模型失败: {e}')

    try:
        from apps.proofs.rag_service import build_case_index, build_template_index
        n_cases = build_case_index()
        n_templates = build_template_index()
        logger.info(f'[Training] RAG索引重建完成: {n_cases} cases, {n_templates} templates')
    except Exception as e:
        logger.warning(f'[Training] RAG索引重建失败: {e}')


def get_best_model_dir():
    """获取最佳训练模型目录（评分最高的已完成任务）"""
    from .models import TrainingJob
    best = TrainingJob.objects.filter(status='completed').order_by('-eval_score').first()
    if best and best.output_dir and os.path.isdir(best.output_dir):
        return best.output_dir
    return None
