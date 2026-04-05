<template>
  <div class="auth-page">
    <div class="auth-bg">
      <div class="floating-shape shape-1"></div>
      <div class="floating-shape shape-2"></div>
      <div class="floating-shape shape-3"></div>
      <div class="grid-overlay"></div>
    </div>
    <div class="auth-card glass-card">
      <div class="auth-header">
        <div class="auth-logo" @click="$router.push('/')">
          <svg width="36" height="36" viewBox="0 0 32 32" fill="none">
            <rect width="32" height="32" rx="8" fill="url(#lg)"/>
            <path d="M16 6L10 12L16 18L22 12L16 6Z" fill="white" opacity="0.9"/>
            <path d="M10 16L16 22L22 16" stroke="white" stroke-width="2" fill="none" opacity="0.7"/>
            <defs><linearGradient id="lg" x1="0" y1="0" x2="32" y2="32"><stop stop-color="#C9963B"/><stop offset="1" stop-color="#E07B5A"/></linearGradient></defs>
          </svg>
          <span class="gradient-text" style="font-size:22px;font-weight:700;">CryptoProof</span>
        </div>
        <h2>欢迎回来</h2>
        <p>登录以使用密码学证明辅助工具</p>
      </div>
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @submit.prevent="handleLogin">
        <el-form-item label="用户名 / 邮箱" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名或邮箱" size="large" prefix-icon="User" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" size="large" prefix-icon="Lock" show-password />
        </el-form-item>
        <el-button type="primary" size="large" round :loading="loading" @click="handleLogin" style="width:100%;margin-top:8px;">登录</el-button>
      </el-form>
      <div class="auth-footer">
        <span>还没有账号？</span>
        <router-link to="/register">立即注册</router-link>
      </div>
      <div class="quick-login">
        <div class="quick-title"><span>快速填充</span></div>
        <div class="quick-accounts">
          <div class="quick-item quick-admin" @click="fillAccount('admin', 'admin123')">
            <div class="quick-role">管理员</div>
            <div class="quick-info">admin / admin123</div>
          </div>
          <div class="quick-item quick-dev" @click="fillAccount('developer1', 'dev123')">
            <div class="quick-role">开发者</div>
            <div class="quick-info">developer1 / dev123</div>
          </div>
          <div class="quick-item quick-user" @click="fillAccount('zhangsan', 'user123')">
            <div class="quick-role">普通用户</div>
            <div class="quick-info">zhangsan / user123</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import api from '@/api'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const formRef = ref()
const loading = ref(false)
const form = ref({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

function fillAccount(username, password) {
  form.value.username = username
  form.value.password = password
}

async function handleLogin() {
  await formRef.value?.validate()
  loading.value = true
  try {
    const res = await api.user.login(form.value)
    if (res.code === 200) {
      userStore.setAuth(res.data)
      ElMessage.success('登录成功')
      const redirect = route.query.redirect || '/'
      router.push(redirect)
    }
  } catch (e) { /* 由拦截器处理 */ }
  finally { loading.value = false }
}
</script>

<style lang="scss" scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #FFFBF5, #FFF5EB, #FFFBF5);
  position: relative;
  overflow: hidden;
}
.auth-bg {
  position: absolute; inset: 0; pointer-events: none;
  .floating-shape { position: absolute; border-radius: 50%; opacity: 0.12; animation: float 8s ease-in-out infinite; }
  .shape-1 { width: 400px; height: 400px; background: radial-gradient(circle, #C9963B, transparent); top: -100px; right: -100px; }
  .shape-2 { width: 300px; height: 300px; background: radial-gradient(circle, #E07B5A, transparent); bottom: -80px; left: -80px; animation-delay: 3s; }
  .shape-3 { width: 250px; height: 250px; background: radial-gradient(circle, #2BAF7C, transparent); top: 40%; left: 15%; animation-delay: 5s; }
  .grid-overlay {
    position: absolute; inset: 0;
    background-image: linear-gradient(rgba(201,150,59,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(201,150,59,0.03) 1px, transparent 1px);
    background-size: 60px 60px;
  }
}
@keyframes float { 0%,100%{transform:translateY(0) scale(1)} 50%{transform:translateY(-20px) scale(1.05)} }
.auth-card {
  width: 420px;
  padding: 40px;
  position: relative;
  z-index: 1;
}
.auth-header {
  text-align: center;
  margin-bottom: 32px;
  .auth-logo { display: flex; align-items: center; justify-content: center; gap: 10px; margin-bottom: 20px; cursor: pointer; }
  h2 { font-size: 22px; font-weight: 700; margin: 0 0 8px; color: var(--text-primary); }
  p { font-size: 14px; color: var(--text-muted); margin: 0; }
}
.auth-footer {
  text-align: center;
  margin-top: 20px;
  font-size: 14px;
  color: var(--text-muted);
  a { color: var(--primary-color); text-decoration: none; font-weight: 500; margin-left: 4px; }
}
.quick-login {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px dashed var(--border-color);
  .quick-title {
    text-align: center;
    margin-bottom: 12px;
    span {
      font-size: 12px;
      color: var(--text-muted);
      background: var(--bg-card);
      padding: 0 12px;
      position: relative;
    }
  }
  .quick-accounts {
    display: flex;
    gap: 8px;
  }
  .quick-item {
    flex: 1;
    padding: 10px 8px;
    border-radius: 8px;
    cursor: pointer;
    text-align: center;
    transition: all 0.2s;
    border: 1px solid var(--border-color);
    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    }
    .quick-role {
      font-size: 12px;
      font-weight: 600;
      margin-bottom: 4px;
    }
    .quick-info {
      font-size: 11px;
      color: var(--text-muted);
      font-family: monospace;
    }
  }
  .quick-admin {
    background: linear-gradient(135deg, rgba(201,150,59,0.08), rgba(224,123,90,0.08));
    border-color: rgba(201,150,59,0.2);
    .quick-role { color: #C9963B; }
    &:hover { border-color: #C9963B; }
  }
  .quick-dev {
    background: linear-gradient(135deg, rgba(43,175,124,0.08), rgba(43,175,124,0.04));
    border-color: rgba(43,175,124,0.2);
    .quick-role { color: #2BAF7C; }
    &:hover { border-color: #2BAF7C; }
  }
  .quick-user {
    background: linear-gradient(135deg, rgba(92,138,230,0.08), rgba(92,138,230,0.04));
    border-color: rgba(92,138,230,0.2);
    .quick-role { color: #5C8AE6; }
    &:hover { border-color: #5C8AE6; }
  }
}
</style>
