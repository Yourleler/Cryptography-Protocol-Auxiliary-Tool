<template>
  <div class="page-container">
    <div class="about-hero">
      <h1 class="section-title">关于系统</h1>
      <p class="section-subtitle">基于大语言模型的密码学规约与可组合安全证明辅助工具</p>
    </div>
    <div class="about-grid">
      <div class="about-card glass-card">
        <h3>系统简介</h3>
        <p>本系统旨在利用大语言模型（DeepSeek API）与 RAG（检索增强生成）技术，为密码学研究者和学习者提供规约证明与可组合安全证明的辅助生成、逻辑校验和学习支持工具。系统集成了经典密码学证明案例库、专用提示词模板库、基于 FAISS 向量检索的智能证明生成、证明逻辑校验、Embedding 模型微调训练等核心功能，实现了从数据管理、模型训练到辅助证明生成的完整闭环。</p>
      </div>
      <div class="about-card glass-card">
        <h3>技术架构</h3>
        <div class="tech-list">
          <div class="tech-row" v-for="t in techs" :key="t.name">
            <div class="tech-dot" :style="{background: t.color}"></div>
            <div><strong>{{ t.name }}</strong><span>{{ t.desc }}</span></div>
          </div>
        </div>
      </div>
      <div class="about-card glass-card">
        <h3>用户角色</h3>
        <div class="role-list">
          <div class="role-item">
            <div class="role-icon" style="background:linear-gradient(135deg,#FFF3E0,#FFE0B2)"><el-icon :size="24" color="#E65100"><User /></el-icon></div>
            <div><strong>研究者/学习者</strong><p>浏览案例、生成证明、逻辑校验、收藏笔记</p></div>
          </div>
          <div class="role-item">
            <div class="role-icon" style="background:linear-gradient(135deg,#E8F5E9,#C8E6C9)"><el-icon :size="24" color="#2E7D32"><Setting /></el-icon></div>
            <div><strong>工具开发者</strong><p>管理案例库、设计提示词模板、构建训练数据集、分析模型能力</p></div>
          </div>
          <div class="role-item">
            <div class="role-icon" style="background:linear-gradient(135deg,#FFF8E1,#FFECB3)"><el-icon :size="24" color="#F57F17"><Key /></el-icon></div>
            <div><strong>系统管理员</strong><p>用户管理、内容审核、数据监控、系统维护</p></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const techs = [
  { name: '大语言模型', desc: 'DeepSeek API（OpenAI兼容格式）', color: '#C9963B' },
  { name: 'RAG 检索增强', desc: 'FAISS 向量检索 + sentence-transformers 语义嵌入', color: '#E07B5A' },
  { name: '模型微调', desc: 'Embedding 微调训练，提升领域语义匹配精度', color: '#E6A23C' },
  { name: '提示工程', desc: '密码学证明专用 Prompt 模板设计', color: '#F56C6C' },
  { name: '后端框架', desc: 'Django + Django REST Framework', color: '#2BAF7C' },
  { name: '前端框架', desc: 'Vue3 + Element Plus + Vite', color: '#5C8AE6' },
  { name: '数据库', desc: 'MySQL 关系型数据库', color: '#9B59B6' },
]
</script>

<style lang="scss" scoped>
.about-hero { text-align: center; margin-bottom: 40px; }
.about-grid { display: grid; gap: 24px; }
.about-card { padding: 32px;
  h3 { font-size: 20px; font-weight: 600; margin: 0 0 16px; color: var(--text-primary); }
  p { font-size: 15px; line-height: 1.8; color: var(--text-secondary); margin: 0; }
}
.tech-list { display: flex; flex-direction: column; gap: 12px; }
.tech-row { display: flex; align-items: center; gap: 12px;
  .tech-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
  strong { display: block; font-size: 14px; color: var(--text-primary); }
  span { font-size: 13px; color: var(--text-muted); }
}
.role-list { display: flex; flex-direction: column; gap: 16px; }
.role-item { display: flex; gap: 16px; align-items: flex-start;
  .role-icon { width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
  strong { display: block; font-size: 15px; margin-bottom: 4px; }
  p { font-size: 13px; color: var(--text-secondary); margin: 0; }
}
</style>
