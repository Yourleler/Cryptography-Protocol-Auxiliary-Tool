<template>
  <div class="front-layout">
    <header class="front-header">
      <div class="header-inner">
        <div class="logo" @click="$router.push('/')">
          <div class="logo-icon">
            <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
              <rect width="32" height="32" rx="8" fill="url(#logo-grad)"/>
              <path d="M16 6L10 12L16 18L22 12L16 6Z" fill="white" opacity="0.9"/>
              <path d="M10 16L16 22L22 16" stroke="white" stroke-width="2" fill="none" opacity="0.7"/>
              <path d="M12 20L16 24L20 20" stroke="white" stroke-width="1.5" fill="none" opacity="0.5"/>
              <defs><linearGradient id="logo-grad" x1="0" y1="0" x2="32" y2="32"><stop stop-color="#C9963B"/><stop offset="1" stop-color="#E07B5A"/></linearGradient></defs>
            </svg>
          </div>
          <span class="logo-text">CryptoProof</span>
        </div>
        <nav class="nav-menu">
          <router-link to="/" class="nav-item" :class="{ active: $route.path === '/' }">首页</router-link>
          <router-link to="/cases" class="nav-item" :class="{ active: $route.path.startsWith('/cases') }">案例库</router-link>
          <router-link to="/proof-assistant" class="nav-item" :class="{ active: $route.path === '/proof-assistant' }">证明辅助</router-link>
          <router-link to="/templates" class="nav-item" :class="{ active: $route.path.startsWith('/templates') }">提示词模板</router-link>
          <router-link to="/about" class="nav-item" :class="{ active: $route.path === '/about' }">关于</router-link>
        </nav>
        <div class="header-actions">
          <template v-if="userStore.isLoggedIn">
            <el-dropdown trigger="click" @command="handleCommand">
              <div class="user-avatar-btn">
                <el-avatar :size="34" :src="userStore.userInfo?.avatar" style="background: var(--primary-color);">
                  {{ userStore.userInfo?.username?.charAt(0)?.toUpperCase() }}
                </el-avatar>
                <span class="user-name">{{ userStore.userInfo?.username }}</span>
                <el-icon><ArrowDown /></el-icon>
              </div>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                  <el-dropdown-item command="favorites">我的收藏</el-dropdown-item>
                  <el-dropdown-item command="notes">学习笔记</el-dropdown-item>
                  <el-dropdown-item command="history">历史记录</el-dropdown-item>
                  <el-dropdown-item v-if="userStore.isAdminOrDev" divided command="dashboard">管理后台</el-dropdown-item>
                  <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <el-button type="primary" round @click="$router.push('/login')">登录</el-button>
            <el-button round @click="$router.push('/register')">注册</el-button>
          </template>
        </div>
      </div>
    </header>
    <main class="front-main">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
    <footer class="front-footer">
      <div class="footer-inner">
        <div class="footer-brand">
          <span class="gradient-text" style="font-weight:700;font-size:18px;">CryptoProof</span>
          <p style="color:var(--text-muted);margin-top:8px;font-size:13px;">基于大语言模型的密码学规约与可组合安全证明辅助工具</p>
        </div>
        <div class="footer-links">
          <div class="footer-col">
            <h4>功能</h4>
            <router-link to="/cases">案例库</router-link>
            <router-link to="/proof-assistant">证明辅助</router-link>
            <router-link to="/templates">提示词模板</router-link>
          </div>
          <div class="footer-col">
            <h4>技术</h4>
            <span>Django + Vue3</span>
            <span>DeepSeek API</span>
            <span>提示工程技术</span>
          </div>
        </div>
        <div class="footer-bottom">
          <span>CryptoProof &copy; 2026. All rights reserved.</span>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'

const userStore = useUserStore()
const router = useRouter()

function handleCommand(cmd) {
  if (cmd === 'logout') {
    ElMessageBox.confirm('确定退出登录？', '提示', { type: 'warning' }).then(() => {
      userStore.logout()
      router.push('/')
    }).catch(() => {})
  } else if (cmd === 'dashboard') {
    router.push('/dashboard')
  } else {
    router.push(`/user/${cmd}`)
  }
}
</script>

<style lang="scss" scoped>
.front-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
.front-header {
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(255, 251, 245, 0.92);
  backdrop-filter: blur(16px);
  border-bottom: 1px solid var(--border-color);
}
.header-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  .logo-text {
    font-size: 20px;
    font-weight: 700;
    background: linear-gradient(135deg, #C9963B, #E07B5A);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
}
.nav-menu {
  display: flex;
  gap: 4px;
  .nav-item {
    padding: 8px 16px;
    border-radius: 8px;
    color: var(--text-secondary);
    text-decoration: none;
    font-size: 14px;
    font-weight: 500;
    transition: all 0.2s;
    &:hover { background: rgba(201, 150, 59, 0.08); color: var(--primary-color); }
    &.active { background: rgba(201, 150, 59, 0.12); color: var(--primary-color); }
  }
}
.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.user-avatar-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 20px;
  transition: background 0.2s;
  &:hover { background: rgba(201, 150, 59, 0.08); }
  .user-name { font-size: 14px; font-weight: 500; color: var(--text-primary); }
}
.front-main {
  flex: 1;
}
.front-footer {
  background: var(--bg-section);
  border-top: 1px solid var(--border-color);
  margin-top: 60px;
}
.footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 48px 20px 24px;
}
.footer-links {
  display: flex;
  gap: 80px;
  margin-top: 24px;
  .footer-col {
    display: flex;
    flex-direction: column;
    gap: 8px;
    h4 { font-size: 14px; font-weight: 600; color: var(--text-primary); margin: 0 0 4px; }
    a, span { font-size: 13px; color: var(--text-muted); text-decoration: none; }
    a:hover { color: var(--primary-color); }
  }
}
.footer-bottom {
  margin-top: 32px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
  text-align: center;
  font-size: 12px;
  color: var(--text-muted);
}
</style>
