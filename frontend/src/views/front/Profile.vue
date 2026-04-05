<template>
  <div class="page-container">
    <h1 class="section-title">个人中心</h1>
    <div class="profile-layout">
      <div class="profile-card glass-card">
        <div class="avatar-section">
          <el-upload :show-file-list="false" :before-upload="uploadAvatar" accept="image/*">
            <el-avatar :size="80" :src="userStore.userInfo?.avatar" style="background:var(--primary-color);cursor:pointer;">
              {{ userStore.userInfo?.username?.charAt(0)?.toUpperCase() }}
            </el-avatar>
          </el-upload>
          <p class="avatar-tip">点击更换头像</p>
        </div>
        <el-form :model="form" label-position="top" style="margin-top:24px;">
          <el-form-item label="用户名"><el-input v-model="form.username" disabled /></el-form-item>
          <el-form-item label="邮箱"><el-input v-model="form.email" /></el-form-item>
          <el-form-item label="手机号"><el-input v-model="form.phone" /></el-form-item>
          <el-form-item label="个人简介"><el-input v-model="form.bio" type="textarea" :rows="3" /></el-form-item>
          <el-button type="primary" @click="saveProfile" :loading="saving">保存修改</el-button>
        </el-form>
      </div>
      <div class="side-panel">
        <div class="info-card glass-card">
          <h3>账户信息</h3>
          <div class="info-row"><span>角色</span><el-tag size="small">{{ roleMap[userStore.userInfo?.role] || '用户' }}</el-tag></div>
          <div class="info-row"><span>注册时间</span><span>{{ userStore.userInfo?.date_joined?.slice(0,10) }}</span></div>
        </div>
        <div class="info-card glass-card">
          <h3>修改密码</h3>
          <el-form :model="pwdForm" label-position="top">
            <el-form-item label="原密码"><el-input v-model="pwdForm.old_password" type="password" show-password /></el-form-item>
            <el-form-item label="新密码"><el-input v-model="pwdForm.new_password" type="password" show-password /></el-form-item>
            <el-button type="primary" @click="changePassword" :loading="changingPwd">修改密码</el-button>
          </el-form>
        </div>
        <div class="info-card glass-card" v-if="userStore.userInfo?.role === 'user'">
          <h3>申请成为开发者</h3>
          <p style="font-size:13px;color:var(--text-secondary);margin:0 0 12px;">提交开发资质申请，审核通过后可管理案例库与模板</p>
          <el-button @click="showDevApply = true">提交申请</el-button>
        </div>
      </div>
    </div>
    <el-dialog v-model="showDevApply" title="申请成为开发者" width="500">
      <el-form :model="devForm" label-position="top">
        <el-form-item label="开发资质描述" required>
          <el-input v-model="devForm.qualification" type="textarea" :rows="4" placeholder="请描述你的密码学研究背景和开发资质..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDevApply = false">取消</el-button>
        <el-button type="primary" @click="submitDevApply" :loading="applyLoading">提交申请</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import api from '@/api'

const userStore = useUserStore()
const saving = ref(false)
const changingPwd = ref(false)
const showDevApply = ref(false)
const applyLoading = ref(false)
const roleMap = { user: '研究者/学习者', developer: '工具开发者', admin: '系统管理员' }

const form = ref({ username: '', email: '', phone: '', bio: '' })
const pwdForm = ref({ old_password: '', new_password: '' })
const devForm = ref({ qualification: '' })

onMounted(() => {
  if (userStore.userInfo) {
    form.value = { username: userStore.userInfo.username, email: userStore.userInfo.email, phone: userStore.userInfo.phone || '', bio: userStore.userInfo.bio || '' }
  }
})

async function uploadAvatar(file) {
  const fd = new FormData(); fd.append('avatar', file)
  try {
    const res = await api.user.uploadAvatar(fd)
    if (res.code === 200) { userStore.fetchProfile(); ElMessage.success('头像更新成功') }
  } catch (e) { /* 忽略 */ }
  return false
}

async function saveProfile() {
  saving.value = true
  try {
    const fd = new FormData()
    fd.append('email', form.value.email)
    fd.append('phone', form.value.phone)
    fd.append('bio', form.value.bio)
    const res = await api.user.updateProfile(fd)
    if (res.code === 200) { userStore.fetchProfile(); ElMessage.success('保存成功') }
  } catch (e) { /* 忽略 */ }
  finally { saving.value = false }
}

async function changePassword() {
  if (!pwdForm.value.old_password || !pwdForm.value.new_password) { ElMessage.warning('请填写密码'); return }
  changingPwd.value = true
  try {
    const res = await api.user.changePassword(pwdForm.value)
    if (res.code === 200) { ElMessage.success('密码修改成功'); pwdForm.value = { old_password: '', new_password: '' } }
  } catch (e) { /* 忽略 */ }
  finally { changingPwd.value = false }
}

async function submitDevApply() {
  if (!devForm.value.qualification.trim()) { ElMessage.warning('请填写资质描述'); return }
  applyLoading.value = true
  try {
    const fd = new FormData(); fd.append('qualification', devForm.value.qualification)
    const res = await api.user.applyDeveloper(fd)
    if (res.code === 200) { showDevApply.value = false; ElMessage.success('申请已提交') }
  } catch (e) { /* 忽略 */ }
  finally { applyLoading.value = false }
}
</script>

<style lang="scss" scoped>
.profile-layout { display: grid; grid-template-columns: 1fr 360px; gap: 24px; margin-top: 24px; }
.profile-card { padding: 32px; }
.avatar-section { text-align: center; .avatar-tip { font-size: 12px; color: var(--text-muted); margin-top: 8px; } }
.side-panel { display: flex; flex-direction: column; gap: 20px; }
.info-card { padding: 24px;
  h3 { font-size: 16px; font-weight: 600; margin: 0 0 16px; }
  .info-row { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; font-size: 14px; color: var(--text-secondary); border-bottom: 1px solid var(--border-color); &:last-child { border-bottom: none; } }
}
</style>
