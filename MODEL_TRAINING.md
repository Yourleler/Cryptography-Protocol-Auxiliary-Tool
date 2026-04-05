# 模型训练说明文档

## 1. 概述

本系统的模型训练模块用于对 Embedding 语义嵌入模型进行领域微调，目标是提升 RAG（检索增强生成）系统在密码学证明领域的语义匹配精度。通过在密码学证明数据集上微调 sentence-transformers 模型，使系统能够更准确地检索与用户查询语义相关的证明案例和训练样本，从而生成更高质量的密码学证明。

### 训练目标

- **提升语义检索精度**：默认的通用嵌入模型对密码学术语（如"规约证明"、"模拟器构造"、"UC可组合安全"等）的语义理解不足，微调后模型能更精确地匹配密码学领域的语义关系。
- **改善 RAG 上下文质量**：检索精度提升直接带来更好的 RAG 上下文，使 LLM 生成的证明更加准确和规范。

---

## 2. 技术方案

### 2.1 基座模型

| 项目 | 说明 |
|------|------|
| 模型名称 | `paraphrase-multilingual-MiniLM-L12-v2` |
| 框架 | sentence-transformers |
| 输出维度 | 384 维 |
| 特点 | 多语言支持（含中文）、轻量级（约120MB）、推理速度快 |
| 来源 | HuggingFace（国内通过 hf-mirror.com 镜像下载） |

### 2.2 训练方法

采用 **余弦相似度损失（CosineSimilarityLoss）** 进行监督微调：

- **训练数据格式**：(查询文本, 正样本文本, 相似度标签) 三元组
- **损失函数**：`CosineSimilarityLoss` — 让语义相似的文本对在向量空间中距离更近
- **优化器**：AdamW（sentence-transformers 默认）
- **学习率调度**：线性预热（warmup_steps = 数据批次数 / 10）

### 2.3 训练依赖

训练前系统会自动检查以下 Python 依赖：

```
torch                    # PyTorch 深度学习框架
sentence-transformers    # 语义嵌入模型训练框架
datasets                 # HuggingFace Datasets 库
accelerate               # HuggingFace 训练加速库
```

如果任何依赖缺失，训练任务会立即标记为失败并提示安装命令。

---

## 3. 数据准备

### 3.1 数据集模型（CryptoDataset）

每个数据集包含基本信息：

| 字段 | 说明 |
|------|------|
| `name` | 数据集名称 |
| `description` | 描述 |
| `source` | 来源类型：手动录入 / 文件导入 / 网络采集 / 系统内置 |
| `source_url` | 来源URL（可选） |
| `item_count` | 数据量统计 |
| `is_active` | 是否启用（启用的数据集参与 RAG 检索） |

### 3.2 数据集样本（DatasetItem）

每个样本是一个"指令-输出"对，字段如下：

| 字段 | 说明 | 训练用途 |
|------|------|----------|
| `instruction` | 指令/问题文本 | 作为查询端（Query） |
| `input_context` | 额外上下文信息（可选） | 拼接到查询端 |
| `output` | 期望的证明输出 | 作为正样本（Positive） |
| `title` | 样本标题 | 生成辅助训练对（标题→输出片段） |
| `category` | 类别（10种密码学证明类别） | 元数据记录 |
| `difficulty` | 难度等级（1-5） | 质量参考 |
| `quality_score` | 质量分数 | 质量参考 |
| `is_validated` | 是否经过人工验证 | 质量参考 |

### 3.3 支持的密码学证明类别

| 类别标识 | 说明 |
|----------|------|
| `reduction` | 规约证明 |
| `simulation` | 模拟证明 |
| `game_based` | 基于游戏的证明 |
| `uc_proof` | UC可组合证明 |
| `zero_knowledge` | 零知识证明 |
| `signature` | 签名方案证明 |
| `encryption` | 加密方案证明 |
| `commitment` | 承诺方案证明 |
| `mpc` | 多方计算证明 |
| `other` | 其他 |

### 3.4 数据导入方式

1. **手动录入**：通过前端管理界面逐条添加样本
2. **JSON 文件批量导入**：上传 JSON 文件，格式为数组，每个元素包含 `instruction`、`output` 等字段
3. **种子数据生成**：系统内置的种子数据生成功能，自动创建示例样本

### 3.5 数据要求

- **最低样本数**：启动训练至少需要 **5 条** 样本（API 层校验），实际训练至少需要 **3 条**
- **推荐样本数**：50 条以上可获得明显效果提升
- **数据质量**：建议使用经过人工验证（`is_validated=True`）的高质量样本

---

## 4. 训练流程详解

训练任务通过后台线程异步执行，共分为 11 个步骤。以下是完整流程：

### 步骤 0：依赖检查

```
检查 torch / sentence-transformers / datasets / accelerate 是否已安装
→ 缺失则标记失败并返回安装提示
```

### 步骤 1：准备训练数据

```
从数据库加载数据集样本 → 构建 (query, positive) 训练对
- query = instruction + input_context（如有）
- positive = output（期望输出）
→ 更新任务的 train_samples 字段
```

### 步骤 2：加载基座模型

```
使用 SentenceTransformer(base_model) 加载基座模型
- 默认模型：paraphrase-multilingual-MiniLM-L12-v2
- 国内自动使用 hf-mirror.com 镜像下载
→ 任务状态更新为 'training'
```

### 步骤 3：构建训练数据集

构建两类训练样本：

1. **主训练对**（相似度标签 = 1.0）：
   - `(instruction + context, output)` — 问题与期望输出的完全匹配对

2. **辅助训练对**（相似度标签 = 0.8）：
   - `(title, output[:500])` — 标题与输出片段的弱匹配对
   - 仅针对有标题的样本生成

```python
# 主训练对
InputExample(texts=[query, positive], label=1.0)

# 辅助训练对（标题→输出片段）
InputExample(texts=[title, output[:500]], label=0.8)
```

使用 `DataLoader` 封装，开启 `shuffle=True` 随机打乱。

### 步骤 4：构建评估器

```
取前 20 条训练对构建 EmbeddingSimilarityEvaluator
- 仅在最后一个 epoch 执行评估
- 如果样本不足 3 条则跳过评估
```

### 步骤 5：设置输出目录

```
输出路径：backend/trained_models/job_{job_id}/
自动创建目录
```

### 步骤 6：逐 Epoch 训练

这是训练的核心步骤。采用 **手动逐 epoch 循环** 而非一次性调用 `model.fit(epochs=N)`，目的是在每个 epoch 结束后更新数据库中的训练进度：

```python
for epoch in range(total_epochs):
    model.fit(
        train_objectives=[(train_dataloader, train_loss)],
        epochs=1,                    # 每次只训练1个epoch
        warmup_steps=...,            # 预热步数 = 数据批次数 / 10
        evaluator=...,               # 仅最后一个epoch执行评估
        output_path=...,             # 仅最后一个epoch保存模型
        optimizer_params={'lr': job.learning_rate},
        show_progress_bar=False,     # 后台运行，不显示进度条
    )
    # 更新数据库：current_epoch, error_message（进度信息）
```

**默认训练参数**：
| 参数 | 默认值 | 说明 |
|------|--------|------|
| `epochs` | 3 | 训练轮数 |
| `batch_size` | 16 | 批次大小 |
| `learning_rate` | 2e-5 | 学习率 |

### 步骤 7：标记完成

```
优先将任务状态设为 'completed'
→ 避免后续可选步骤（保存/评估）异常导致状态不更新
```

### 步骤 8：保存模型

```
model.save(output_dir)
→ 保存微调后的完整模型文件到输出目录
```

保存的模型文件包括：
- `config.json` — 模型配置
- `model.safetensors` / `pytorch_model.bin` — 模型权重
- `tokenizer.json` / `tokenizer_config.json` — 分词器
- `sentence_bert_config.json` — sentence-transformers 配置

### 步骤 9：评估最终分数

使用训练数据的前 20 条计算 **平均余弦相似度** 作为最终评估指标：

```python
# 编码查询文本和正样本文本
q_embs = model.encode(q_texts, normalize_embeddings=True)
a_embs = model.encode(a_texts, normalize_embeddings=True)

# 计算每对的余弦相似度
cos_sims = np.sum(q_embs * a_embs, axis=1)

# 取平均值作为评估分数
final_score = np.mean(cos_sims)
```

该分数反映微调后模型在训练数据上的语义匹配能力，值域为 [0, 1]，越高越好。

### 步骤 10：保存训练元数据

在输出目录中保存 `training_meta.json`：

```json
{
  "job_id": 1,
  "base_model": "paraphrase-multilingual-MiniLM-L12-v2",
  "dataset_id": 3,
  "train_samples": 50,
  "epochs": 3,
  "eval_score": 0.8723,
  "categories": ["reduction", "uc_proof", "zero_knowledge"]
}
```

### 步骤 11：自动重建 RAG 索引

训练完成后自动执行以下操作：

1. **重新加载嵌入模型**：调用 `reload_embedding_model()` 清除缓存的旧模型，下次使用时自动加载评分最高的微调模型
2. **重建案例索引**：将所有已审核通过的案例重新编码为向量并写入 FAISS 索引
3. **重建模板索引**：将所有已审核通过的模板重新编码为向量并写入 FAISS 索引

这确保了微调模型训练完成后，RAG 检索系统立即使用新模型的向量表示。

---

## 5. 训练任务状态机

```
pending（待执行）
    │
    ▼ [用户点击"启动训练"]
preparing（数据准备中）
    │
    ▼ [数据加载完成，模型加载完成]
training（训练中）
    │
    ├──▶ failed（失败）  ← 任何步骤异常
    │
    ▼ [所有epoch完成]
completed（已完成）
```

| 状态 | 说明 | error_message 内容 |
|------|------|---------------------|
| `pending` | 任务已创建，等待启动 | 空 |
| `preparing` | 正在加载数据和模型 | "正在下载/加载基座模型..." |
| `training` | 训练进行中 | "训练 epoch 2/3..." |
| `completed` | 训练成功完成 | 空 |
| `failed` | 训练失败 | 具体错误信息 |

---

## 6. 微调模型的自动加载机制

### 6.1 模型选择策略

RAG 服务在初始化嵌入模型时执行以下逻辑：

```
1. 查询数据库中 status='completed' 且 eval_score 最高的训练任务
2. 检查该任务的 output_dir 是否存在
3. 如果存在 → 加载微调模型
4. 如果不存在 → 加载默认模型 paraphrase-multilingual-MiniLM-L12-v2
```

代码位置：`backend/apps/proofs/rag_service.py` → `get_embedding_model()` → `_get_finetuned_model_dir()`

### 6.2 模型热更新

训练完成后通过 `reload_embedding_model()` 实现模型热更新：

```python
def reload_embedding_model():
    global _embedding_model
    _embedding_model = None       # 清除缓存
    return get_embedding_model()  # 下次调用时重新加载最佳模型
```

这意味着训练完成后，无需重启后端服务，新的证明生成请求会自动使用微调后的模型。

---

## 7. RAG 检索流程（使用微调模型）

训练完成后，证明生成的 RAG 检索流程如下：

```
用户输入 → [微调嵌入模型] → 384维向量
                                │
                ┌───────────────┴───────────────┐
                ▼                               ▼
    训练数据集实时检索                    FAISS案例索引检索
    （DatasetItem表,                  （case_index.faiss,
     前200条, 余弦相似度              预构建, Top-K近邻搜索）
     > 0.3 阈值过滤, Top-2）           Top-3
                │                               │
                └───────────────┬───────────────┘
                                ▼
                    合并为 RAG 上下文文本
                                │
                                ▼
                    注入到 LLM 提示词中
                                │
                                ▼
                    DeepSeek API 生成证明
```

### 7.1 检索来源

| 来源 | 检索方式 | 默认数量 | 相似度阈值 |
|------|----------|----------|------------|
| 训练数据集样本 | 实时向量计算 + 排序 | Top-2 | > 0.3 |
| 审核通过的案例 | FAISS 索引搜索 | Top-3（可配置） | 无 |

### 7.2 上下文格式

```
【训练样本1】{title}
问题：{instruction前200字}
证明：{output前500字}

【参考案例1】{title}（{proof_type}）
描述：{description}
内容摘要：{content_preview}
```

---

## 8. 前端操作指南

### 8.1 数据集管理页面（/dashboard/datasets）

1. **创建数据集**：点击"新增数据集"，填写名称、描述、来源类型
2. **添加样本**：进入数据集详情，手动添加或批量导入 JSON
3. **种子数据**：点击"生成种子数据"自动创建示例样本

### 8.2 训练管理页面（/dashboard/model-training）

1. **创建训练任务**：选择数据集，设置训练参数（轮数、批次大小、学习率）
2. **启动训练**：点击"启动"按钮（需数据集至少5条样本）
3. **查看进度**：页面实时显示当前 epoch、状态信息
4. **查看结果**：训练完成后查看评估分数（平均余弦相似度）

### 8.3 训练参数建议

| 场景 | epochs | batch_size | learning_rate |
|------|--------|------------|---------------|
| 小数据集（<50条） | 5-10 | 8 | 3e-5 |
| 中等数据集（50-200条） | 3-5 | 16 | 2e-5 |
| 大数据集（>200条） | 2-3 | 32 | 1e-5 |

---

## 9. 文件清单

| 文件路径 | 职责 |
|----------|------|
| `backend/apps/datasets/models.py` | 数据模型：CryptoDataset、DatasetItem、TrainingJob |
| `backend/apps/datasets/views.py` | API 视图：数据集CRUD、样本CRUD、训练任务CRUD+启动 |
| `backend/apps/datasets/training_service.py` | **核心训练逻辑**：微调流程、评估、模型保存、RAG重建 |
| `backend/apps/datasets/serializers.py` | 序列化器：DatasetSerializer、DatasetItemSerializer、TrainingJobSerializer |
| `backend/apps/datasets/urls.py` | URL路由配置 |
| `backend/apps/proofs/rag_service.py` | RAG 服务：嵌入模型管理、FAISS索引、检索逻辑 |
| `backend/apps/proofs/management/commands/build_rag_index.py` | 手动重建 RAG 索引的管理命令 |
| `frontend/src/views/admin/DatasetManage.vue` | 前端数据集管理页面 |
| `frontend/src/views/admin/ModelTraining.vue` | 前端训练管理页面 |
| `backend/trained_models/` | 微调模型输出目录 |
| `backend/rag_index/` | FAISS 向量索引存储目录 |

---

## 10. 常见问题

### Q1：训练失败提示"依赖缺失"

```bash
pip install torch sentence-transformers datasets accelerate
```

### Q2：模型下载失败

系统已配置使用 `hf-mirror.com` 镜像。如仍失败，可手动设置：

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

### Q3：训练后 RAG 检索效果没有提升

- 检查训练样本质量，确保 instruction 和 output 语义匹配
- 增加训练样本数量（建议50条以上）
- 适当增加训练轮数
- 查看评估分数（eval_score），理想值 > 0.7

### Q4：如何手动重建 RAG 索引

```bash
cd backend
python manage.py build_rag_index
```

### Q5：如何回退到默认模型

删除 `backend/trained_models/` 目录下对应的训练输出文件夹，或将对应训练任务删除，然后重启后端服务。
