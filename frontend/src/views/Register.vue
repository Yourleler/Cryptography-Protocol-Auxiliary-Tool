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
            <rect width="32" height="32" rx="8" fill="url(#rg)"/>
            <path d="M16 6L10 12L16 18L22 12L16 6Z" fill="white" opacity="0.9"/>
            <path d="M10 16L16 22L22 16" stroke="white" stroke-width="2" fill="none" opacity="0.7"/>
            <defs><linearGradient id="rg" x1="0" y1="0" x2="32" y2="32"><stop stop-color="#C9963B"/><stop offset="1" stop-color="#E07B5A"/></linearGradient></defs>
          </svg>
          <span class="gradient-text" style="font-size:22px;font-weight:700;">CryptoProof</span>
        </div>
        <h2>创建账号</h2>
        <p>注册以开始探索密码学证明世界</p>
      </div>
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @submit.prevent="handleRegister">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" size="large" prefix-icon="User" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="请输入邮箱" size="large" prefix-icon="Message" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="请输入密码(至少6位)" size="large" prefix-icon="Lock" show-password />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirm_password">
          <el-input v-model="form.confirm_password" type="password" placeholder="请再次输入密码" size="large" prefix-icon="Lock" show-password />
        </el-form-item>
        <el-button type="primary" size="large" round :loading="loading" @click="handleRegister" style="width:100%;margin-top:8px;">注册</el-button>
      </el-form>
      <div class="auth-footer">
        <span>已有账号？</span>
        <router-link to="/login">立即登录</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import api from '@/api'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref()
const loading = ref(false)
const form = ref({ username: '', email: '', password: '', confirm_password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  email: [{ required: true, message: '请输入邮箱', trigger: 'blur' }, { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }, { min: 6, message: '密码至少6位', trigger: 'blur' }],
  confirm_password: [{ required: true, message: '请确认密码', trigger: 'blur' },
    { validator: (r, v, cb) => v !== form.value.password ? cb(new Error('两次密码不一致')) : cb(), trigger: 'blur' }],
}

async function handleRegister() {
  await formRef.value?.validate()
  loading.value = true
  try {
    const res = await api.user.register(form.value)
    if (res.code === 200) {
      userStore.setAuth(res.data)
      ElMessage.success('注册成功')
      router.push('/')
    }
  } catch (e) { /* 已处理 */ }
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
.auth-card { width: 420px; padding: 40px; position: relative; z-index: 1; }
.auth-header {
  text-align: center; margin-bottom: 28px;
  .auth-logo { display: flex; align-items: center; justify-content: center; gap: 10px; margin-bottom: 20px; cursor: pointer; }
  h2 { font-size: 22px; font-weight: 700; margin: 0 0 8px; color: var(--text-primary); }
  p { font-size: 14px; color: var(--text-muted); margin: 0; }
}
.auth-footer {
  text-align: center; margin-top: 20px; font-size: 14px; color: var(--text-muted);
  a { color: var(--primary-color); text-decoration: none; font-weight: 500; margin-left: 4px; }
}
</style>
