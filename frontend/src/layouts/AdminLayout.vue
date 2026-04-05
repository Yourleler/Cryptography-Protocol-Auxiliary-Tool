<template>
  <div class="admin-layout">
    <aside class="admin-sidebar">
      <div class="sidebar-logo" @click="$router.push('/dashboard')">
        <svg width="28" height="28" viewBox="0 0 32 32" fill="none">
          <rect width="32" height="32" rx="8" fill="url(#alogo)"/>
          <path d="M16 6L10 12L16 18L22 12L16 6Z" fill="white" opacity="0.9"/>
          <path d="M10 16L16 22L22 16" stroke="white" stroke-width="2" fill="none" opacity="0.7"/>
          <defs><linearGradient id="alogo" x1="0" y1="0" x2="32" y2="32"><stop stop-color="#C9963B"/><stop offset="1" stop-color="#E07B5A"/></linearGradient></defs>
        </svg>
        <span>管理后台</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        :router="true"
        background-color="transparent"
        text-color="#6B6560"
        active-text-color="#C9963B"
        :collapse="false"
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataAnalysis /></el-icon>
          <span>数据概览</span>
        </el-menu-item>

        <el-sub-menu index="user-group" v-if="userStore.isAdmin">
          <template #title><el-icon><User /></el-icon><span>用户管理</span></template>
          <el-menu-item index="/dashboard/users">用户列表</el-menu-item>
          <el-menu-item index="/dashboard/developers">开发者审核</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="content-group">
          <template #title><el-icon><Document /></el-icon><span>内容管理</span></template>
          <el-menu-item index="/dashboard/cases">案例管理</el-menu-item>
          <el-menu-item index="/dashboard/templates">模板管理</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="ml-group">
          <template #title><el-icon><Cpu /></el-icon><span>模型训练</span></template>
          <el-menu-item index="/dashboard/datasets">数据集管理</el-menu-item>
          <el-menu-item index="/dashboard/model-training">训练管理</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="dev-tools">
          <template #title><el-icon><TrendCharts /></el-icon><span>开发者工具</span></template>
          <el-menu-item index="/dashboard/analytics">模型能力分析</el-menu-item>
          <el-menu-item index="/dashboard/interaction-flow">交互流程优化</el-menu-item>
          <el-menu-item index="/dashboard/template-eval">模板效果评估</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="system-group" v-if="userStore.isAdmin">
          <template #title><el-icon><Setting /></el-icon><span>系统管理</span></template>
          <el-menu-item index="/dashboard/logs">审计日志</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </aside>
    <div class="admin-body">
      <header class="admin-header">
        <div class="admin-breadcrumb">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/dashboard' }">管理后台</el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentTitle">{{ currentTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="admin-header-right">
          <el-dropdown trigger="click">
            <div class="admin-user-btn">
              <el-avatar :size="30" style="background: var(--primary-color);">
                {{ userStore.userInfo?.username?.charAt(0)?.toUpperCase() }}
              </el-avatar>
              <span>{{ userStore.userInfo?.username }}</span>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="handleLogout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>
      <main class="admin-main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const titleMap = {
  '/dashboard': '',
  '/dashboard/users': '用户列表',
  '/dashboard/developers': '开发者审核',
  '/dashboard/cases': '案例管理',
  '/dashboard/templates': '模板管理',
  '/dashboard/analytics': '模型能力分析',
  '/dashboard/interaction-flow': '交互流程优化',
  '/dashboard/template-eval': '模板效果评估',
  '/dashboard/datasets': '数据集管理',
  '/dashboard/model-training': '训练管理',
  '/dashboard/logs': '审计日志',
}

const currentTitle = computed(() => titleMap[route.path] || '')

function handleLogout() {
  ElMessageBox.confirm('确定退出登录？', '提示', { type: 'warning' }).then(() => {
    userStore.logout()
    router.push('/login')
  }).catch(() => {})
}
</script>

<style lang="scss" scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: var(--bg-warm);
}
.admin-sidebar {
  width: 220px;
  background: var(--bg-card);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  bottom: 0;
  left: 0;
  z-index: 10;
  overflow-y: auto;
}
.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 20px 16px;
  cursor: pointer;
  border-bottom: 1px solid var(--border-color);
  margin-bottom: 8px;
  span {
    font-size: 16px;
    font-weight: 700;
    background: linear-gradient(135deg, #C9963B, #E07B5A);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
}
.admin-body {
  flex: 1;
  margin-left: 220px;
  display: flex;
  flex-direction: column;
}
.admin-header {
  height: 56px;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 9;
}
.admin-header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.admin-user-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  span { font-size: 14px; color: var(--text-primary); }
}
.admin-main {
  padding: 24px;
  flex: 1;
}
:deep(.el-menu) {
  border-right: none !important;
  .el-menu-item, .el-sub-menu__title {
    font-size: 13px;
    height: 44px;
    line-height: 44px;
    border-radius: 8px;
    margin: 2px 8px;
    &:hover { background: rgba(201, 150, 59, 0.06) !important; }
    &.is-active { background: rgba(201, 150, 59, 0.1) !important; font-weight: 600; }
  }
}
</style>
