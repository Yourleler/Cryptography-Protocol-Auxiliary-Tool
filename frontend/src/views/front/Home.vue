<template>
  <div class="home-page">
    <section class="hero-section crypto-pattern">
      <div class="hero-bg-effects">
        <div class="floating-shape shape-1"></div>
        <div class="floating-shape shape-2"></div>
        <div class="floating-shape shape-3"></div>
        <div class="grid-overlay"></div>
      </div>
      <div class="hero-content">
        <div class="hero-badge">Powered by LLM</div>
        <h1 class="hero-title">
          <span>密码学证明</span>
          <span class="gradient-text">智能辅助工具</span>
        </h1>
        <p class="hero-desc">基于大语言模型与提示工程技术，辅助密码学研究者进行规约证明与可组合安全证明的生成、校验与学习</p>
        <div class="hero-actions">
          <el-button type="primary" size="large" round @click="$router.push('/proof-assistant')">
            开始使用
            <el-icon class="el-icon--right"><Right /></el-icon>
          </el-button>
          <el-button size="large" round @click="$router.push('/cases')">浏览案例库</el-button>
        </div>
        <div class="hero-stats">
          <div class="stat-item">
            <span class="stat-num">{{ stats.caseCount || 8 }}</span>
            <span class="stat-label">证明案例</span>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <span class="stat-num">{{ stats.templateCount || 6 }}</span>
            <span class="stat-label">提示词模板</span>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <span class="stat-num">{{ stats.userCount || 7 }}</span>
            <span class="stat-label">注册用户</span>
          </div>
        </div>
      </div>
    </section>

    <section class="features-section page-container">
      <div class="section-header">
        <h2 class="section-title">核心功能</h2>
        <p class="section-subtitle">全方位的密码学证明辅助能力</p>
      </div>
      <div class="features-grid">
        <div class="feature-card card-hover" v-for="f in features" :key="f.title">
          <div class="feature-icon" :style="{ background: f.bg }">
            <el-icon :size="28" :style="{ color: f.color }"><component :is="f.icon" /></el-icon>
          </div>
          <h3>{{ f.title }}</h3>
          <p>{{ f.desc }}</p>
        </div>
      </div>
    </section>

    <section class="cases-section page-container">
      <div class="section-header">
        <h2 class="section-title">精选案例</h2>
        <p class="section-subtitle">经典密码学证明案例，助力学习研究</p>
      </div>
      <div class="cases-grid">
        <div
          class="case-card card-hover"
          v-for="c in recentCases"
          :key="c.id"
          @click="$router.push(`/cases/${c.id}`)"
        >
          <div class="case-type">
            <el-tag size="small" :class="c.proof_type === 'reduction' ? 'tag-reduction' : 'tag-composable'">
              {{ c.proof_type === 'reduction' ? '规约证明' : '可组合安全证明' }}
            </el-tag>
          </div>
          <h3 class="case-title">{{ c.title }}</h3>
          <p class="case-desc">{{ c.description }}</p>
          <div class="case-meta">
            <span><el-icon><User /></el-icon> {{ c.author_name }}</span>
            <span><el-icon><View /></el-icon> {{ c.view_count }}</span>
          </div>
        </div>
      </div>
      <div class="section-more">
        <el-button round @click="$router.push('/cases')">查看全部案例 <el-icon><Right /></el-icon></el-button>
      </div>
    </section>

    <section class="tech-section">
      <div class="page-container">
        <div class="section-header">
          <h2 class="section-title">技术架构</h2>
          <p class="section-subtitle">前沿技术栈驱动的智能辅助系统</p>
        </div>
        <div class="tech-grid">
          <div class="tech-item" v-for="t in techStack" :key="t.name">
            <div class="tech-dot" :style="{ background: t.color }"></div>
            <div>
              <h4>{{ t.name }}</h4>
              <p>{{ t.desc }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'

const stats = ref({})
const recentCases = ref([])

const features = [
  { title: '证明案例浏览', desc: '查看经典规约证明与可组合安全证明案例，理解证明逻辑框架', icon: 'Collection', bg: 'linear-gradient(135deg, #FFF3E0, #FFE0B2)', color: '#E65100' },
  { title: '证明辅助生成', desc: '上传非形式化描述，通过LLM交互获取逻辑连贯的证明步骤', icon: 'MagicStick', bg: 'linear-gradient(135deg, #E8F5E9, #C8E6C9)', color: '#2E7D32' },
  { title: '证明逻辑校验', desc: '提交证明步骤，系统辅助识别并提示潜在的逻辑漏洞', icon: 'CircleCheck', bg: 'linear-gradient(135deg, #FFF8E1, #FFECB3)', color: '#F57F17' },
  { title: '提示词模板调用', desc: '选择专用提示词模板，快速生成符合场景的证明指令', icon: 'Files', bg: 'linear-gradient(135deg, #FCE4EC, #F8BBD0)', color: '#C62828' },
  { title: '案例收藏', desc: '将优质证明案例和模板收藏至个人中心，便于后续复用', icon: 'Star', bg: 'linear-gradient(135deg, #F3E5F5, #E1BEE7)', color: '#7B1FA2' },
  { title: '学习笔记', desc: '在案例页面添加笔记，记录理解难点与补充思路', icon: 'EditPen', bg: 'linear-gradient(135deg, #E0F2F1, #B2DFDB)', color: '#00695C' },
]

const techStack = [
  { name: '大语言模型', desc: 'DeepSeek，强大的中文理解与推理能力', color: '#C9963B' },
  { name: '提示工程', desc: '专为密码学证明场景设计的提示词模板体系', color: '#E07B5A' },
  { name: 'Django 后端', desc: 'Python 生态成熟框架，高效的 API 开发', color: '#2BAF7C' },
  { name: 'Vue3 前端', desc: '响应式现代前端框架，流畅的用户体验', color: '#5C8AE6' },
  { name: 'MySQL 数据库', desc: '可靠的关系型数据库，保障数据安全', color: '#9B59B6' },
  { name: '形式化验证辅助', desc: '密码学证明逻辑校验与漏洞识别', color: '#E67E22' },
]

onMounted(async () => {
  try {
    const res = await api.cases.getPublicList({ page: 1, page_size: 6 })
    if (res.code === 200) recentCases.value = res.data.list
  } catch (e) { /* 忽略 */ }
})
</script>

<style lang="scss" scoped>
.hero-section {
  position: relative;
  padding: 100px 20px 80px;
  text-align: center;
  overflow: hidden;
  background: linear-gradient(180deg, #FFFBF5 0%, #FFF5EB 50%, #FFFBF5 100%);
}
.hero-bg-effects {
  position: absolute;
  inset: 0;
  pointer-events: none;
}
.floating-shape {
  position: absolute;
  border-radius: 50%;
  opacity: 0.15;
  animation: float 8s ease-in-out infinite;
}
.shape-1 {
  width: 300px; height: 300px;
  background: radial-gradient(circle, #C9963B, transparent);
  top: -50px; right: -50px;
  animation-delay: 0s;
}
.shape-2 {
  width: 200px; height: 200px;
  background: radial-gradient(circle, #E07B5A, transparent);
  bottom: -30px; left: 10%;
  animation-delay: 3s;
}
.shape-3 {
  width: 250px; height: 250px;
  background: radial-gradient(circle, #2BAF7C, transparent);
  top: 30%; left: -60px;
  animation-delay: 5s;
}
.grid-overlay {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(201, 150, 59, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(201, 150, 59, 0.03) 1px, transparent 1px);
  background-size: 60px 60px;
}
@keyframes float {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-20px) scale(1.05); }
}
.hero-content {
  position: relative;
  z-index: 1;
  max-width: 700px;
  margin: 0 auto;
}
.hero-badge {
  display: inline-block;
  padding: 6px 16px;
  background: linear-gradient(135deg, rgba(201,150,59,0.15), rgba(224,123,90,0.15));
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
  color: var(--primary-color);
  margin-bottom: 24px;
}
.hero-title {
  font-size: 48px;
  font-weight: 800;
  line-height: 1.2;
  margin: 0 0 20px;
  span { display: block; }
}
.hero-desc {
  font-size: 16px;
  color: var(--text-secondary);
  line-height: 1.8;
  margin: 0 0 36px;
}
.hero-actions {
  display: flex;
  justify-content: center;
  gap: 12px;
  margin-bottom: 48px;
}
.hero-stats {
  display: inline-flex;
  align-items: center;
  gap: 32px;
  padding: 20px 40px;
  background: rgba(255,255,255,0.7);
  backdrop-filter: blur(8px);
  border-radius: 16px;
  border: 1px solid rgba(255,255,255,0.8);
}
.stat-item {
  text-align: center;
  .stat-num { display: block; font-size: 28px; font-weight: 700; color: var(--primary-color); }
  .stat-label { font-size: 13px; color: var(--text-muted); }
}
.stat-divider {
  width: 1px; height: 36px; background: var(--border-color);
}
.section-header {
  text-align: center;
  margin-bottom: 40px;
}
.features-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}
.feature-card {
  padding: 32px 24px;
  text-align: center;
  .feature-icon {
    width: 60px; height: 60px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 20px;
  }
  h3 { font-size: 17px; font-weight: 600; margin: 0 0 10px; color: var(--text-primary); }
  p { font-size: 13px; color: var(--text-secondary); line-height: 1.6; margin: 0; }
}
.cases-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}
.case-card {
  padding: 24px;
  cursor: pointer;
  .case-type { margin-bottom: 12px; }
  .case-title { font-size: 16px; font-weight: 600; margin: 0 0 10px; line-height: 1.4; color: var(--text-primary); }
  .case-desc { font-size: 13px; color: var(--text-secondary); line-height: 1.6; margin: 0 0 16px;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .case-meta {
    display: flex; gap: 16px; font-size: 12px; color: var(--text-muted);
    span { display: flex; align-items: center; gap: 4px; }
  }
}
.section-more {
  text-align: center;
  margin-top: 32px;
}
.tech-section {
  background: var(--bg-section);
  padding: 60px 0;
  margin-top: 40px;
}
.tech-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}
.tech-item {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 20px;
  background: var(--bg-card);
  border-radius: var(--radius-md);
  border: 1px solid var(--border-color);
  .tech-dot { width: 10px; height: 10px; border-radius: 50%; margin-top: 5px; flex-shrink: 0; }
  h4 { font-size: 15px; font-weight: 600; margin: 0 0 4px; color: var(--text-primary); }
  p { font-size: 13px; color: var(--text-secondary); margin: 0; line-height: 1.5; }
}
</style>
