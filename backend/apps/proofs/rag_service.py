"""
RAG（检索增强生成）服务模块
基于FAISS向量检索 + sentence-transformers语义嵌入
提供案例语义检索、模板推荐、漏洞案例匹配等功能
"""
import os
import json
import logging
import numpy as np
import faiss
from pathlib import Path
from django.conf import settings

logger = logging.getLogger(__name__)

# 向量索引存储路径
INDEX_DIR = Path(settings.BASE_DIR) / 'rag_index'
INDEX_DIR.mkdir(exist_ok=True)
CASE_INDEX_PATH = INDEX_DIR / 'case_index.faiss'
CASE_META_PATH = INDEX_DIR / 'case_meta.json'
TEMPLATE_INDEX_PATH = INDEX_DIR / 'template_index.faiss'
TEMPLATE_META_PATH = INDEX_DIR / 'template_meta.json'

# 嵌入模型（延迟加载）
_embedding_model = None
EMBEDDING_DIM = 384  # paraphrase-multilingual-MiniLM-L12-v2 输出维度


def get_embedding_model():
    """延迟加载嵌入模型，优先使用微调后的模型"""
    global _embedding_model
    if _embedding_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            # 优先加载微调后的模型
            finetuned_dir = _get_finetuned_model_dir()
            if finetuned_dir:
                _embedding_model = SentenceTransformer(finetuned_dir)
                logger.info(f'已加载微调嵌入模型: {finetuned_dir}')
            else:
                model_name = 'paraphrase-multilingual-MiniLM-L12-v2'
                _embedding_model = SentenceTransformer(model_name)
                logger.info(f'已加载默认嵌入模型: {model_name}')
        except Exception as e:
            logger.error(f'加载嵌入模型失败: {e}')
            raise
    return _embedding_model


def _get_finetuned_model_dir():
    """获取最佳微调模型目录"""
    try:
        from apps.datasets.training_service import get_best_model_dir
        return get_best_model_dir()
    except Exception:
        return None


def reload_embedding_model():
    """重新加载嵌入模型（训练完成后调用）"""
    global _embedding_model
    _embedding_model = None
    return get_embedding_model()


def encode_texts(texts):
    """将文本列表编码为向量"""
    model = get_embedding_model()
    embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return np.array(embeddings, dtype='float32')


def encode_text(text):
    """将单个文本编码为向量"""
    return encode_texts([text])[0]


class FAISSIndex:
    """FAISS向量索引管理器"""

    def __init__(self, index_path, meta_path):
        self.index_path = Path(index_path)
        self.meta_path = Path(meta_path)
        self.index = None
        self.metadata = []

    def build(self, texts, metadata_list):
        """构建索引"""
        if not texts:
            logger.warning('没有文本数据，跳过索引构建')
            return

        INDEX_DIR.mkdir(parents=True, exist_ok=True)

        embeddings = encode_texts(texts)
        dim = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(dim)  # 内积相似度（已归一化=余弦相似度）
        self.index.add(embeddings)
        self.metadata = metadata_list

        faiss.write_index(self.index, str(self.index_path))
        with open(self.meta_path, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False)

        logger.info(f'索引构建完成: {len(texts)} 条记录, 维度 {dim}')

    def load(self):
        """加载已有索引"""
        if self.index is not None:
            return True
        if not self.index_path.exists() or not self.meta_path.exists():
            return False
        try:
            self.index = faiss.read_index(str(self.index_path))
            with open(self.meta_path, 'r', encoding='utf-8') as f:
                self.metadata = json.load(f)
            logger.info(f'索引加载成功: {self.index.ntotal} 条记录')
            return True
        except Exception as e:
            logger.error(f'索引加载失败: {e}')
            return False

    def search(self, query_text, top_k=3):
        """搜索最相关的记录"""
        if not self.load():
            return []
        if self.index.ntotal == 0:
            return []

        query_vec = encode_text(query_text).reshape(1, -1)
        scores, indices = self.index.search(query_vec, min(top_k, self.index.ntotal))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.metadata):
                continue
            item = self.metadata[idx].copy()
            item['score'] = float(score)
            results.append(item)
        return results

    def add_item(self, text, meta):
        """增量添加单条记录"""
        if not self.load():
            self.build([text], [meta])
            return

        vec = encode_text(text).reshape(1, -1)
        self.index.add(vec)
        self.metadata.append(meta)

        faiss.write_index(self.index, str(self.index_path))
        with open(self.meta_path, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False)

    def reset(self):
        """重置索引"""
        self.index = None
        self.metadata = []
        if self.index_path.exists():
            self.index_path.unlink()
        if self.meta_path.exists():
            self.meta_path.unlink()


# 全局索引实例
case_index = FAISSIndex(CASE_INDEX_PATH, CASE_META_PATH)
template_index = FAISSIndex(TEMPLATE_INDEX_PATH, TEMPLATE_META_PATH)


def build_case_index():
    """从数据库构建案例向量索引"""
    from apps.cases.models import ProofCase
    cases = ProofCase.objects.filter(status='approved')

    texts = []
    meta_list = []
    for c in cases:
        text = f'{c.title} {c.proof_type} {c.description} {c.content[:500]}'
        texts.append(text)
        meta_list.append({
            'id': c.id,
            'title': c.title,
            'proof_type': c.proof_type,
            'description': c.description[:200],
            'content_preview': c.content[:300],
        })

    case_index.reset()
    if texts:
        case_index.build(texts, meta_list)
    return len(texts)


def build_template_index():
    """从数据库构建模板向量索引"""
    from apps.prompts.models import PromptTemplate
    templates = PromptTemplate.objects.filter(status='approved')

    texts = []
    meta_list = []
    for t in templates:
        text = f'{t.name} {t.proof_type} {t.description} {t.content[:300]}'
        texts.append(text)
        meta_list.append({
            'id': t.id,
            'name': t.name,
            'proof_type': t.proof_type,
            'description': t.description[:200],
        })

    template_index.reset()
    if texts:
        template_index.build(texts, meta_list)
    return len(texts)


def search_similar_cases(query, top_k=3):
    """搜索最相关的证明案例"""
    return case_index.search(query, top_k)


def search_similar_templates(query, top_k=3):
    """搜索最匹配的提示词模板"""
    return template_index.search(query, top_k)


def build_rag_context(query, top_k=3):
    """构建RAG上下文：检索相关案例 + 训练数据集样本，并格式化为提示词上下文"""
    context_parts = []
    all_refs = []

    # 1. 从训练数据集检索相关样本（微调数据优先）
    dataset_samples = _search_dataset_samples(query, top_k=2)
    for i, s in enumerate(dataset_samples, 1):
        context_parts.append(
            f'【训练样本{i}】{s["title"]}\n'
            f'问题：{s["instruction"][:200]}\n'
            f'证明：{s["output"][:500]}'
        )
        all_refs.append({'id': s.get('id', 0), 'title': s['title'], 'score': s.get('score', 0), 'source': 'dataset'})

    # 2. 从案例库检索
    cases = search_similar_cases(query, top_k)
    for i, c in enumerate(cases, 1):
        context_parts.append(
            f'【参考案例{i}】{c["title"]}（{c["proof_type"]}）\n'
            f'描述：{c["description"]}\n'
            f'内容摘要：{c["content_preview"]}'
        )
        all_refs.append({'id': c.get('id', 0), 'title': c['title'], 'score': round(c.get('score', 0), 3), 'source': 'case'})

    if not context_parts:
        return '', []

    context = '\n\n'.join(context_parts)
    return context, all_refs


def _search_dataset_samples(query, top_k=2):
    """从训练数据集中语义检索最相关的样本"""
    try:
        from apps.datasets.models import DatasetItem
        items = list(DatasetItem.objects.filter(
            dataset__is_active=True
        ).values('id', 'title', 'instruction', 'input_context', 'output', 'category')[:200])
        if not items:
            return []
        texts = [f'{it["title"]} {it["instruction"]}' for it in items]
        query_vec = encode_text(query).reshape(1, -1)
        item_vecs = encode_texts(texts)
        import numpy as np
        scores = np.dot(item_vecs, query_vec.T).flatten()
        top_indices = np.argsort(scores)[::-1][:top_k]
        results = []
        for idx in top_indices:
            if scores[idx] > 0.3:
                item = items[idx].copy()
                item['score'] = round(float(scores[idx]), 3)
                results.append(item)
        return results
    except Exception as e:
        logger.warning(f'训练数据集检索失败: {e}')
        return []


def build_vulnerability_context(proof_text, top_k=3):
    """构建漏洞检测RAG上下文：检索相关案例中的常见漏洞"""
    cases = search_similar_cases(proof_text, top_k)
    if not cases:
        return ''

    context_parts = ['以下是与该证明相关的参考案例，请参考其中的逻辑结构来检测漏洞：']
    for i, c in enumerate(cases, 1):
        context_parts.append(f'参考{i}：{c["title"]}（{c["proof_type"]}）- {c["description"]}')

    return '\n'.join(context_parts)
