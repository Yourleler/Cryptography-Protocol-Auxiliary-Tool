import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/',
    component: () => import('@/layouts/FrontLayout.vue'),
    children: [
      { path: '', name: 'Home', component: () => import('@/views/front/Home.vue') },
      { path: 'cases', name: 'Cases', component: () => import('@/views/front/Cases.vue') },
      { path: 'cases/:id', name: 'CaseDetail', component: () => import('@/views/front/CaseDetail.vue') },
      { path: 'proof-assistant', name: 'ProofAssistant', component: () => import('@/views/front/ProofAssistant.vue') },
      { path: 'templates', name: 'Templates', component: () => import('@/views/front/Templates.vue') },
      { path: 'templates/:id', name: 'TemplateDetail', component: () => import('@/views/front/TemplateDetail.vue') },
      { path: 'about', name: 'About', component: () => import('@/views/front/About.vue') },
    ],
  },
  {
    path: '/user',
    component: () => import('@/layouts/FrontLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: 'profile', name: 'Profile', component: () => import('@/views/front/Profile.vue') },
      { path: 'favorites', name: 'Favorites', component: () => import('@/views/front/Favorites.vue') },
      { path: 'notes', name: 'Notes', component: () => import('@/views/front/Notes.vue') },
      { path: 'history', name: 'History', component: () => import('@/views/front/History.vue') },
    ],
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
  },
  {
    path: '/dashboard',
    component: () => import('@/layouts/AdminLayout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      { path: '', name: 'Dashboard', component: () => import('@/views/admin/Dashboard.vue') },
      { path: 'users', name: 'UserManage', component: () => import('@/views/admin/UserManage.vue') },
      { path: 'developers', name: 'DeveloperManage', component: () => import('@/views/admin/DeveloperManage.vue') },
      { path: 'cases', name: 'CaseManage', component: () => import('@/views/admin/CaseManage.vue') },
      { path: 'templates', name: 'TemplateManage', component: () => import('@/views/admin/TemplateManage.vue') },
      { path: 'datasets', name: 'DatasetManage', component: () => import('@/views/admin/DatasetManage.vue') },
      { path: 'model-training', name: 'ModelTraining', component: () => import('@/views/admin/ModelTraining.vue') },
      { path: 'analytics', name: 'Analytics', component: () => import('@/views/admin/Analytics.vue') },
      { path: 'interaction-flow', name: 'InteractionFlow', component: () => import('@/views/admin/InteractionFlow.vue') },
      { path: 'template-eval', name: 'TemplateEval', component: () => import('@/views/admin/TemplateEval.vue') },
      { path: 'logs', name: 'AuditLogs', component: () => import('@/views/admin/AuditLogs.vue') },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  const role = userStore.userInfo?.role

  if (to.meta.requiresAuth && !userStore.token) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }
  if (to.meta.requiresAdmin && !['admin', 'developer'].includes(role)) {
    next({ name: 'Home' })
    return
  }
  // admin/developer 访问前台页面时重定向到后台
  const frontPaths = ['/', '/cases', '/proof-assistant', '/templates', '/about', '/user']
  if (userStore.token && ['admin', 'developer'].includes(role)) {
    const isFront = frontPaths.some(p => to.path === p || (p !== '/' && to.path.startsWith(p + '/')))
    if (isFront && to.path !== '/login' && to.path !== '/register') {
      next({ path: '/dashboard' })
      return
    }
  }
  next()
})

export default router
