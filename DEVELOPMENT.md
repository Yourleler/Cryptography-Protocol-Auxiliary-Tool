# 基于大语言模型的密码学规约与可组合安全证明辅助工具 — 开发文档

## 1. 项目概述

本系统是一个面向密码学研究者和学习者的智能辅助工具平台，利用大语言模型（DeepSeek API）与 RAG（检索增强生成）技术，提供密码学规约证明与可组合安全证明的辅助生成、逻辑校验、案例学习和提示词模板管理等核心功能。系统采用前后端分离架构，后端基于 Django REST Framework，前端基于 Vue3 + Element Plus。

---

## 2. 技术栈

### 2.1 后端

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.x | 后端开发语言 |
| Django | 4.2.x | Web 框架 |
| Django REST Framework | - | RESTful API 构建 |
| MySQL | - | 关系型数据库 |
| DeepSeek API | deepseek-chat | 大语言模型，OpenAI 兼容格式 |
| FAISS | - | 向量相似度检索引擎 |
| sentence-transformers | paraphrase-multilingual-MiniLM-L12-v2 | 语义嵌入模型（支持微调） |
| JWT (PyJWT) | - | 用户认证与鉴权 |
| python-dotenv | - | 环境变量管理 |

### 2.2 前端

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue | 3.x | 前端框架（Composition API + `<script setup>`） |
| Vite | - | 构建工具与开发服务器 |
| Element Plus | - | UI 组件库 |
| Vue Router | 4.x | 前端路由 |
| Pinia | - | 状态管理 |
| Axios | - | HTTP 请求库 |
| ECharts | - | 数据可视化图表 |
| SCSS | - | 样式预处理器 |

### 2.3 部署与环境

| 项目 | 说明 |
|------|------|
| 后端服务地址 | `http://0.0.0.0:8000` |
| 前端开发地址 | `http://localhost:5173` |
| 环境变量文件 | `backend/.env` |
| 数据库 | MySQL（配置于 `.env`） |
| LLM API | DeepSeek API（`DEEPSEEK_API_KEY` 配置于 `.env`） |

---

## 3. 系统架构

### 3.1 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                     前端 (Vue3 + Element Plus)            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ 前台页面  │  │ 用户中心  │  │ 管理后台  │  │ 开发工具  │ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘ │
│       └──────────────┴──────────────┴──────────────┘      │
│                         Axios HTTP                        │
└───────────────────────────┬─────────────────────────────┘
                            │ /api/*
┌───────────────────────────┴─────────────────────────────┐
│                  后端 (Django REST Framework)              │
│  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ │
│  │ users  │ │ cases  │ │prompts │ │ proofs │ │ system │ │
│  └────────┘ └────────┘ └────────┘ └────────┘ └────────┘ │
│  ┌────────┐ ┌────────┐ ┌──────────────────────────────┐ │
│  │datasets│ │ notes  │ │    RAG Service (FAISS)        │ │
│  └────────┘ └────────┘ └──────────────────────────────┘ │
└──────┬─────────────┬─────────────────┬──────────────────┘
       │             │                 │
   ┌───┴───┐   ┌─────┴─────┐   ┌──────┴──────┐
   │ MySQL │   │DeepSeek API│   │sentence-    │
   │       │   │            │   │transformers │
   └───────┘   └────────────┘   └─────────────┘
```

### 3.2 后端应用模块

| 模块 | 目录 | 职责 |
|------|------|------|
| `users` | `apps/users/` | 用户注册/登录、JWT 认证、个人资料、开发者申请与审核 |
| `cases` | `apps/cases/` | 证明案例 CRUD、审核流程、收藏、轮播图管理 |
| `prompts` | `apps/prompts/` | 提示词模板 CRUD、审核流程、使用统计、模板评估 |
| `proofs` | `apps/proofs/` | 证明生成（LLM调用）、逻辑校验、RAG 上下文构建、异步任务 |
| `datasets` | `apps/datasets/` | 训练数据集管理、样本 CRUD、数据导入、模型训练任务 |
| `notes` | `apps/notes/` | 用户学习笔记 CRUD |
| `system` | `apps/system/` | 系统配置、仪表盘统计、审计日志、文件上传、语义搜索 |

### 3.3 数据库模型（ER 关系）

```
User (用户)
 ├── ProofCase (证明案例) — author
 ├── PromptTemplate (提示词模板) — author
 ├── ProofGeneration (证明生成记录) — user
 ├── ProofValidation (证明校验记录) — user
 ├── DeveloperApplication (开发者申请) — user
 ├── Favorite (收藏) — user
 ├── Note (学习笔记) — user
 ├── CryptoDataset (数据集) — creator
 ├── TrainingJob (训练任务) — creator
 └── TemplateEvaluation (模板评估) — evaluator

ProofCase ← Note (案例关联笔记)
PromptTemplate ← ProofGeneration (模板关联生成记录)
PromptTemplate ← TemplateEvaluation (模板关联评估)
CryptoDataset ← DatasetItem (数据集关联样本)
CryptoDataset ← TrainingJob (数据集关联训练任务)
ProofGeneration ← ProofValidation (生成记录关联校验)
```

---

## 4. 角色权限体系

系统定义三种用户角色，权限严格分层：

### 4.1 研究者/学习者（`user`）

普通前台用户，拥有以下权限：

- **案例浏览**：浏览已审核通过的证明案例列表和详情
- **证明辅助生成**：输入非形式化描述，选择提示词模板，调用 LLM 生成证明
- **证明逻辑校验**：提交证明步骤，系统辅助识别逻辑漏洞并给出改进建议
- **模板浏览**：查看已审核通过的提示词模板
- **收藏管理**：收藏/取消收藏案例和模板
- **学习笔记**：在案例页面添加、编辑、删除个人学习笔记
- **历史记录**：查看个人的证明生成和校验历史
- **个人资料**：修改个人信息、头像、密码
- **开发者申请**：提交开发者角色申请（需管理员审核）

### 4.2 工具开发者（`developer`）

在管理后台工作，不可访问前台页面，拥有以下权限：

- **案例管理**：创建、编辑、删除自己的证明案例；可将案例保存为草稿或提交审核，但不能自行将状态设为"已通过"
- **模板管理**：创建、编辑、删除自己的提示词模板；同样只能保存草稿或提交审核
- **数据集管理**：创建数据集、添加/编辑/删除样本、导入数据、生成种子数据
- **模型训练**：创建和管理 Embedding 微调训练任务
- **模型能力分析**：查看证明生成和校验的统计分析图表
- **交互流程优化**：调整 RAG 参数（`rag_top_k`、`temperature`、`top_p`），参数实时保存到系统配置
- **模板效果评估**：选择两个模板进行 A/B 对比测试，评估生成质量
- **数据概览**：查看个人维度的统计数据（我的案例/模板各状态数量、我的生成/校验次数、近7日生成趋势图）

### 4.3 系统管理员（`admin`）

拥有全部权限，额外包括：

- **用户管理**：查看所有用户、禁用/启用用户账号
- **开发者审核**：审核开发者申请（通过/拒绝）
- **案例审核**：在列表中直接通过/拒绝待审核案例，或在编辑弹窗中设置任意状态
- **模板审核**：同上
- **轮播图管理**：管理首页轮播图（新增、编辑、删除、排序）
- **审计日志**：查看系统操作日志
- **数据概览**：查看全局统计数据（注册用户数、开发者数、案例/模板审核状态统计、全局生成/校验总量、RAG 向量索引数量）

### 4.4 路由访问控制

- **admin / developer** 登录后访问前台页面（首页、案例库、证明辅助等）会被自动重定向到 `/dashboard`
- **user** 访问 `/dashboard` 会被重定向到首页
- 未登录用户访问需认证页面会被重定向到登录页

---

## 5. 功能模块详述

### 5.1 用户系统（`users`）

#### 5.1.1 注册与登录

用户通过邮箱 + 用户名 + 密码注册账号，注册后默认角色为"研究者/学习者"。登录成功后后端签发 JWT Token（有效期7天），前端将 Token 存储在 `localStorage` 中，后续请求通过 `Authorization: Bearer <token>` 头部携带认证信息。Token 过期或无效时前端自动跳转登录页。

#### 5.1.2 个人资料管理

用户可修改用户名、邮箱、手机号、个人简介，支持上传头像（文件上传至服务器 `avatars/` 目录）。支持修改密码（需验证旧密码）。

#### 5.1.3 开发者申请

普通用户可提交"开发者申请"，填写开发资质描述并上传资质附件。管理员在后台审核通过后，用户角色自动升级为 `developer`，审核拒绝则保持原角色。用户可查看自己的申请记录和审核状态。

#### 5.1.4 数据模型

- **User**：继承 `AbstractUser`，扩展 `role`（角色）、`status`（账号状态）、`avatar`、`phone`、`bio` 等字段
- **DeveloperApplication**：记录开发者申请信息，包含 `qualification`（资质描述）、`attachment`（附件）、`status`（审核状态）、`reviewed_by`（审核人）、`review_comment`（审核意见）

### 5.2 证明案例库（`cases`）

#### 5.2.1 案例数据结构

每个证明案例包含以下核心字段：

- **标题**（title）：案例名称
- **证明类型**（proof_type）：规约证明（reduction）或可组合安全证明（composable）
- **描述**（description）：案例简要描述
- **证明背景**（background）：密码学背景知识
- **逻辑框架**（logic_framework）：证明的逻辑结构描述
- **证明内容**（content）：完整的证明步骤
- **逻辑要点**（key_points）：关键逻辑推理节点
- **适用场景**（applicable_scenario）：该证明适用的密码学场景
- **封面图片**（cover_image）：可选封面图
- **审核状态**（status）：草稿 → 待审核 → 已通过/已拒绝

#### 5.2.2 前台案例浏览

前台用户可浏览所有审核通过的案例，支持按证明类型筛选和关键词搜索。案例详情页展示完整证明内容，并自动递增浏览量。用户可在详情页收藏案例、添加学习笔记。

#### 5.2.3 后台案例管理

开发者可创建新案例，编辑和删除自己的案例。案例创建后默认为"草稿"状态，开发者可通过"提交审核"按钮将状态改为"待审核"。**开发者无法直接将案例设为"已通过"**，必须由管理员审核。管理员可查看所有案例，并在列表中直接操作审核通过或拒绝。

#### 5.2.4 审核通过后自动更新 RAG 索引

案例审核通过后，系统自动将案例内容编码为向量并更新 FAISS 索引，使新案例立即可被 RAG 检索系统利用。

#### 5.2.5 收藏与轮播图

用户可收藏案例和模板（`Favorite` 模型，支持 `case` 和 `template` 两种类型）。管理员可管理首页轮播图（`CarouselImage` 模型，支持排序和启用/禁用）。

### 5.3 提示词模板（`prompts`）

#### 5.3.1 模板数据结构

- **名称**（name）：模板名称
- **描述**（description）：模板功能说明
- **内容**（content）：模板正文，使用 `{input}` 作为用户输入的占位符
- **证明类型**（proof_type）：规约证明 / 可组合安全 / 通用
- **分类**（category）：自定义分类标签
- **使用次数**（usage_count）：记录模板被调用的次数
- **审核状态**（status）：与案例相同的四阶段审核流程

#### 5.3.2 模板使用流程

用户在证明辅助生成页面选择模板后，系统将模板内容中的 `{input}` 替换为用户输入的非形式化描述，拼接 RAG 检索到的上下文信息，构成最终的 LLM 提示词。每次调用模板时自动递增使用次数。

#### 5.3.3 模板评估

开发者可对模板进行评估（`TemplateEvaluation`），包含评分（score）、准确率（accuracy_rate）和评估意见（comment）。模板效果评估页面支持选择两个模板进行 A/B 对比测试，串行提交生成任务（间隔2秒以避免 API 限流），支持3分钟超时保护。

### 5.4 证明生成与校验（`proofs`）

#### 5.4.1 证明辅助生成

这是系统的核心功能。完整的生成流程如下：

1. **用户输入**：用户输入非形式化的密码学证明描述
2. **模板选择**：可选择已审核通过的提示词模板
3. **RAG 检索**：使用 sentence-transformers 模型将用户输入编码为向量，通过 FAISS 在案例库和训练数据集样本中检索最相关的 Top-K 个参考内容（K 值可在交互流程优化页面配置，默认为3）
4. **提示词构造**：将模板内容、RAG 检索结果和用户输入拼接为最终提示词
5. **LLM 调用**：调用 DeepSeek API（`deepseek-chat` 模型）生成证明，支持配置 `temperature`（默认0.3）和 `top_p`（默认0.8）
6. **异步处理**：生成任务在后台线程中执行，前端通过轮询 `task-status` 接口获取任务状态和结果
7. **结果展示**：生成完成后展示证明文本和 RAG 参考来源

#### 5.4.2 证明逻辑校验

用户可对已生成的证明进行逻辑校验：

1. 系统将证明文本构造为校验专用的提示词
2. 调用 DeepSeek API 分析证明步骤的逻辑完整性
3. 返回校验结果（通过/存在问题/校验失败）、发现的问题列表和改进建议

#### 5.4.3 DeepSeek API 调用机制

- 使用 OpenAI 兼容格式调用 DeepSeek API
- 支持最多3次自动重试（限流时等待 10-40 秒，超时时等待 10-30 秒）
- 请求超时时间设置为180秒
- `temperature` 和 `top_p` 从系统配置（`SystemConfig`）动态读取

#### 5.4.4 数据模型

- **ProofGeneration**：记录每次证明生成的输入文本、输出文本、使用的模板、状态（processing/completed/failed）、模型名称、Token 数
- **ProofValidation**：记录校验输入、发现的问题、改进建议、校验结果（pass/has_issues/failed）

### 5.5 RAG 检索增强生成服务（`proofs/rag_service`）

#### 5.5.1 技术方案

系统采用 FAISS（Facebook AI Similarity Search）作为向量检索引擎，配合 sentence-transformers 模型进行语义嵌入编码。向量维度为 384（MiniLM-L12-v2 输出维度）。

#### 5.5.2 索引结构

系统维护两套独立的 FAISS 索引：

- **案例索引**（case_index.faiss）：存储审核通过的证明案例向量
- **模板索引**（template_index.faiss）：存储审核通过的提示词模板向量

每套索引配套一个 JSON 元数据文件，存储向量对应的文本和元信息。

#### 5.5.3 嵌入模型

默认使用 `paraphrase-multilingual-MiniLM-L12-v2` 多语言语义嵌入模型。系统支持使用微调后的模型替代默认模型——当检测到训练任务输出目录中存在微调模型时，自动加载微调版本。微调模型显著提升了密码学领域术语的语义匹配精度。

#### 5.5.4 检索流程

1. 将查询文本通过嵌入模型编码为384维向量
2. 在 FAISS 索引中执行近似最近邻搜索
3. 返回 Top-K 个最相似的文档及其相似度分数
4. 将检索结果格式化为上下文文本注入到 LLM 提示词中

### 5.6 训练数据集管理（`datasets`）

#### 5.6.1 数据集

每个数据集（`CryptoDataset`）包含名称、描述、来源类型（手动录入/文件导入/网络采集/系统内置）、来源URL、数据量统计和启用状态。

#### 5.6.2 数据集样本

每个样本（`DatasetItem`）是一个"指令-输出"对，包含以下字段：

- **标题**：样本描述性标题
- **类别**：支持10种密码学证明类别（规约证明、模拟证明、基于游戏的证明、UC可组合证明、零知识证明、签名方案证明、加密方案证明、承诺方案证明、多方计算证明、其他）
- **指令/问题**（instruction）：作为模型输入的指令
- **输入上下文**（input_context）：可选的额外上下文信息
- **期望输出**（output）：期望的证明输出
- **来源论文**：学术论文出处
- **难度**：1-5级难度评估
- **质量分数**：质量评估分数
- **是否已验证**：标记样本是否经过人工验证

支持通过 JSON 文件批量导入样本，以及系统内置的种子数据生成功能。

#### 5.6.3 模型训练任务

`TrainingJob` 模型记录 Embedding 微调训练任务，支持配置：

- **模型类型**：Embedding 微调 / LoRA 微调
- **基座模型**：默认 `paraphrase-multilingual-MiniLM-L12-v2`
- **训练参数**：训练轮数（epochs）、批次大小（batch_size）、学习率（learning_rate）
- **训练状态**：待执行 → 数据准备中 → 训练中 → 已完成/失败
- **训练指标**：当前轮数、训练 Loss、评估分数

训练完成后模型输出到指定目录，RAG 服务自动检测并加载微调模型。

### 5.7 学习笔记（`notes`）

用户可在案例详情页添加个人学习笔记，记录理解难点与补充思路。笔记与案例和用户关联，支持增删改查。用户中心提供笔记列表页面，展示所有个人笔记并支持跳转到关联案例。

### 5.8 系统管理（`system`）

#### 5.8.1 系统配置

`SystemConfig` 模型以键值对形式存储系统级配置参数，当前主要用于存储 RAG 参数：

- `rag_top_k`：RAG 检索返回的 Top-K 数量（默认3）
- `temperature`：LLM 生成温度（默认0.3）
- `top_p`：LLM 采样的 Top-P 值（默认0.8）

这些参数在"交互流程优化"页面由开发者/管理员调整，调整后立即生效于所有新的证明生成请求。

#### 5.8.2 仪表盘统计

仪表盘根据用户角色返回不同维度的统计数据：

- **管理员**：全局统计（注册用户数、开发者数、案例/模板各状态数量、生成/校验总量、RAG 向量索引数量）
- **开发者**：个人统计（我的案例/模板各状态数量、我的生成/校验次数）
- 两者都包含近7日证明生成趋势图数据

#### 5.8.3 审计日志

记录系统关键操作的审计日志（`AuditLog`），包含操作人、操作类型、目标类型/ID、详情和 IP 地址。管理员可在后台查看和筛选日志记录。

#### 5.8.4 语义搜索

提供面向前台的语义搜索接口（无需登录），基于 RAG 索引对案例和模板进行语义检索。

---

## 6. API 接口总览

### 6.1 用户模块 `/api/users/`

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | `/register/` | 用户注册 | 公开 |
| POST | `/login/` | 用户登录 | 公开 |
| GET/PUT | `/profile/` | 个人资料查看/修改 | 已登录 |
| POST | `/avatar/` | 上传头像 | 已登录 |
| POST | `/change-password/` | 修改密码 | 已登录 |
| POST | `/developer/apply/` | 提交开发者申请 | user |
| GET | `/developer/apply/` | 查看我的申请 | user |
| GET | `/manage/` | 用户列表 | admin |
| PUT | `/manage/<id>/status/` | 启用/禁用用户 | admin |
| GET | `/developer/applications/` | 开发者申请列表 | admin |
| PUT | `/developer/applications/<id>/` | 审核开发者申请 | admin |

### 6.2 案例模块 `/api/cases/`

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/public/` | 公开案例列表 | 公开 |
| GET | `/public/<id>/` | 公开案例详情 | 公开 |
| GET | `/manage/` | 管理案例列表 | developer/admin |
| POST | `/manage/` | 创建案例 | developer/admin |
| GET | `/manage/<id>/` | 案例详情（管理） | 作者/admin |
| PUT | `/manage/<id>/` | 更新案例 | 作者/admin |
| DELETE | `/manage/<id>/` | 删除案例 | 作者/admin |
| PUT | `/audit/<id>/` | 审核案例 | admin |
| GET/POST/DELETE | `/favorites/` | 收藏管理 | 已登录 |
| GET | `/carousel/` | 轮播图列表 | 公开 |
| GET/POST/PUT/DELETE | `/carousel/manage/` | 轮播图管理 | admin |

### 6.3 模板模块 `/api/prompts/`

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/public/` | 公开模板列表 | 公开 |
| GET | `/public/<id>/` | 公开模板详情 | 公开 |
| GET | `/manage/` | 管理模板列表 | developer/admin |
| POST | `/manage/` | 创建模板 | developer/admin |
| GET | `/manage/<id>/` | 模板详情（管理） | 作者/admin |
| PUT | `/manage/<id>/` | 更新模板 | 作者/admin |
| DELETE | `/manage/<id>/` | 删除模板 | 作者/admin |
| PUT | `/audit/<id>/` | 审核模板 | admin |
| POST | `/use/<id>/` | 使用模板 | 已登录 |
| GET/POST | `/evaluations/<id>/` | 模板评估 | developer/admin |

### 6.4 证明模块 `/api/proofs/`

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | `/generate/` | 提交证明生成任务 | 已登录 |
| POST | `/validate/` | 提交证明校验 | 已登录 |
| GET | `/history/` | 生成历史 | 已登录 |
| GET | `/validations/` | 校验历史 | 已登录 |
| GET | `/analytics/` | 统计分析 | developer/admin |
| GET | `/task-status/<type>/<id>/` | 查询任务状态 | 已登录 |

### 6.5 笔记模块 `/api/notes/`

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/` | 笔记列表 | 已登录 |
| POST | `/` | 创建笔记 | 已登录 |
| PUT | `/<id>/` | 更新笔记 | 作者 |
| DELETE | `/<id>/` | 删除笔记 | 作者 |
| GET | `/case/<caseId>/` | 某案例的笔记 | 已登录 |

### 6.6 系统模块 `/api/system/`

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/config/` | 获取系统配置 | admin/developer |
| PUT | `/config/` | 更新系统配置 | admin/developer |
| GET | `/dashboard/` | 仪表盘统计 | admin/developer |
| GET | `/audit-logs/` | 审计日志 | admin |
| POST | `/upload/` | 文件上传 | 已登录 |
| GET | `/semantic-search/` | 语义搜索 | 公开 |

### 6.7 数据集模块 `/api/datasets/`

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/` | 数据集列表 | developer/admin |
| POST | `/` | 创建数据集 | developer/admin |
| GET | `/<id>/` | 数据集详情（含样本） | developer/admin |
| DELETE | `/<id>/` | 删除数据集 | 创建者/admin |
| POST | `/<id>/items/` | 添加样本 | developer/admin |
| PUT | `/<id>/items/<itemId>/` | 更新样本 | developer/admin |
| DELETE | `/<id>/items/<itemId>/` | 删除样本 | developer/admin |
| POST | `/<id>/import/` | 批量导入样本 | developer/admin |
| POST | `/<id>/seed/` | 生成种子数据 | developer/admin |
| GET | `/training-jobs/` | 训练任务列表 | developer/admin |
| POST | `/training-jobs/` | 创建训练任务 | developer/admin |
| GET | `/training-jobs/<id>/` | 训练任务详情 | developer/admin |
| DELETE | `/training-jobs/<id>/` | 删除训练任务 | developer/admin |
| POST | `/training-jobs/<id>/start/` | 启动训练 | developer/admin |

---

## 7. 前端页面结构

### 7.1 前台页面（FrontLayout）

仅对 `user` 角色可见，admin/developer 自动重定向到后台。

| 路由 | 组件 | 功能 |
|------|------|------|
| `/` | `Home.vue` | 首页：Hero区域、功能特性展示、最新案例、技术栈介绍 |
| `/cases` | `Cases.vue` | 案例库列表：按类型筛选、搜索、分页浏览 |
| `/cases/:id` | `CaseDetail.vue` | 案例详情：证明内容、收藏、笔记 |
| `/proof-assistant` | `ProofAssistant.vue` | 证明辅助生成：输入描述、选模板、生成证明、逻辑校验 |
| `/templates` | `Templates.vue` | 模板列表：按类型筛选、浏览 |
| `/templates/:id` | `TemplateDetail.vue` | 模板详情 |
| `/about` | `About.vue` | 关于系统：简介、技术架构、角色说明 |
| `/user/profile` | `Profile.vue` | 个人资料管理 |
| `/user/favorites` | `Favorites.vue` | 我的收藏 |
| `/user/notes` | `Notes.vue` | 我的笔记 |
| `/user/history` | `History.vue` | 生成/校验历史 |

### 7.2 管理后台（AdminLayout）

仅对 `admin` 和 `developer` 角色可见。

| 路由 | 组件 | 功能 | 可见角色 |
|------|------|------|----------|
| `/dashboard` | `Dashboard.vue` | 数据概览（角色自适应） | admin/developer |
| `/dashboard/users` | `UserManage.vue` | 用户管理 | admin |
| `/dashboard/developers` | `DeveloperManage.vue` | 开发者审核 | admin |
| `/dashboard/cases` | `CaseManage.vue` | 案例管理 | admin/developer |
| `/dashboard/templates` | `TemplateManage.vue` | 模板管理 | admin/developer |
| `/dashboard/datasets` | `DatasetManage.vue` | 数据集管理 | admin/developer |
| `/dashboard/model-training` | `ModelTraining.vue` | 训练管理 | admin/developer |
| `/dashboard/analytics` | `Analytics.vue` | 模型能力分析 | admin/developer |
| `/dashboard/interaction-flow` | `InteractionFlow.vue` | 交互流程优化 | admin/developer |
| `/dashboard/template-eval` | `TemplateEval.vue` | 模板效果评估 | admin/developer |
| `/dashboard/carousel` | `CarouselManage.vue` | 轮播图管理 | admin |
| `/dashboard/logs` | `AuditLogs.vue` | 审计日志 | admin |

---

## 8. 环境配置

### 8.1 环境变量（`backend/.env`）

```env
SECRET_KEY=<Django密钥>
DEBUG=True
DB_NAME=cryptool
DB_USER=root
DB_PASSWORD=<数据库密码>
DB_HOST=localhost
DB_PORT=3306
JWT_SECRET=<JWT签名密钥>
DEEPSEEK_API_KEY=<DeepSeek API Key>
DEEPSEEK_BASE_URL=https://api.deepseek.com
HF_ENDPOINT=https://hf-mirror.com
```

### 8.2 启动命令

```bash
# 后端
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 0.0.0.0:8000

# 前端开发
cd frontend
npm install
npm run dev

# 前端构建
npm run build

# 构建RAG索引
python manage.py build_rag_index
```

---

## 9. 项目目录结构

```
Cryptography-Protocol-Auxiliary-Tool/
├── backend/
│   ├── .env                        # 环境变量
│   ├── manage.py                   # Django管理命令
│   ├── requirements.txt            # Python依赖
│   ├── cryptool/
│   │   ├── settings.py             # Django配置
│   │   ├── urls.py                 # 根URL配置
│   │   └── wsgi.py
│   ├── apps/
│   │   ├── users/                  # 用户模块
│   │   │   ├── models.py           # User, DeveloperApplication
│   │   │   ├── views.py            # 注册/登录/资料/开发者审核
│   │   │   ├── serializers.py
│   │   │   └── urls.py
│   │   ├── cases/                  # 案例模块
│   │   │   ├── models.py           # ProofCase, Favorite, CarouselImage
│   │   │   ├── views.py            # CRUD/审核/收藏/轮播图
│   │   │   ├── serializers.py
│   │   │   └── urls.py
│   │   ├── prompts/                # 模板模块
│   │   │   ├── models.py           # PromptTemplate, TemplateEvaluation
│   │   │   ├── views.py            # CRUD/审核/使用/评估
│   │   │   ├── serializers.py
│   │   │   └── urls.py
│   │   ├── proofs/                 # 证明模块
│   │   │   ├── models.py           # ProofGeneration, ProofValidation
│   │   │   ├── views.py            # 生成/校验/历史/分析
│   │   │   ├── rag_service.py      # RAG检索服务
│   │   │   ├── urls.py
│   │   │   └── management/commands/
│   │   │       └── build_rag_index.py  # RAG索引构建命令
│   │   ├── datasets/               # 数据集模块
│   │   │   ├── models.py           # CryptoDataset, DatasetItem, TrainingJob
│   │   │   ├── views.py            # 数据集/样本/训练CRUD
│   │   │   ├── serializers.py
│   │   │   └── urls.py
│   │   ├── notes/                  # 笔记模块
│   │   │   ├── models.py           # Note
│   │   │   ├── views.py
│   │   │   └── urls.py
│   │   └── system/                 # 系统模块
│   │       ├── models.py           # SystemConfig, AuditLog
│   │       ├── views.py            # 配置/仪表盘/日志/上传/搜索
│   │       ├── serializers.py
│   │       └── urls.py
│   └── rag_index/                  # FAISS向量索引存储目录
│       ├── case_index.faiss
│       ├── case_meta.json
│       ├── template_index.faiss
│       └── template_meta.json
├── frontend/
│   ├── package.json
│   ├── vite.config.js              # Vite配置（含API代理）
│   ├── src/
│   │   ├── main.js                 # 应用入口
│   │   ├── App.vue                 # 根组件
│   │   ├── api/
│   │   │   └── index.js            # Axios HTTP客户端与API定义
│   │   ├── stores/
│   │   │   └── user.js             # Pinia用户状态管理
│   │   ├── router/
│   │   │   └── index.js            # Vue Router路由与守卫
│   │   ├── layouts/
│   │   │   ├── FrontLayout.vue     # 前台布局（导航+页脚）
│   │   │   └── AdminLayout.vue     # 后台布局（侧边栏+头部）
│   │   └── views/
│   │       ├── front/              # 前台页面
│   │       ├── admin/              # 后台页面
│   │       ├── Login.vue           # 登录页
│   │       └── Register.vue        # 注册页
│   └── dist/                       # 构建输出目录
└── DEVELOPMENT.md                  # 本文档
```
