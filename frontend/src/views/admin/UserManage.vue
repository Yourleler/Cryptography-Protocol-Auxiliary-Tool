<template>
  <div>
    <h2 style="font-size:22px;font-weight:700;margin:0 0 24px;">用户管理</h2>
    <div class="filter-row">
      <el-select v-model="filters.role" placeholder="角色筛选" clearable style="width:140px;" @change="loadUsers">
        <el-option label="研究者/学习者" value="user" />
        <el-option label="开发者" value="developer" />
        <el-option label="管理员" value="admin" />
      </el-select>
      <el-select v-model="filters.status" placeholder="状态筛选" clearable style="width:120px;" @change="loadUsers">
        <el-option label="正常" value="active" />
        <el-option label="禁用" value="disabled" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="搜索用户名/邮箱" prefix-icon="Search" clearable style="width:220px;" @keyup.enter="loadUsers" @clear="loadUsers" />
    </div>
    <el-table :data="users" v-loading="loading" stripe style="width:100%;">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="username" label="用户名" width="120" />
      <el-table-column prop="email" label="邮箱" width="200" />
      <el-table-column prop="role" label="角色" width="120">
        <template #default="{row}">
          <el-tag size="small">{{ roleMap[row.role] }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="80">
        <template #default="{row}">
          <el-tag :type="row.status === 'active' ? 'success' : 'danger'" size="small">{{ row.status === 'active' ? '正常' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="date_joined" label="注册时间" width="120">
        <template #default="{row}">{{ row.date_joined?.slice(0,10) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{row}">
          <el-button v-if="row.status === 'active'" type="danger" text size="small" @click="toggleStatus(row, 'disabled')">禁用</el-button>
          <el-button v-else type="success" text size="small" @click="toggleStatus(row, 'active')">启用</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="display:flex;justify-content:flex-end;margin-top:16px;" v-if="total > filters.page_size">
      <el-pagination background layout="prev, pager, next" :total="total" :page-size="filters.page_size" v-model:current-page="filters.page" @current-change="loadUsers" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/api'

const loading = ref(false)
const users = ref([])
const total = ref(0)
const filters = ref({ role: '', status: '', keyword: '', page: 1, page_size: 10 })
const roleMap = { user: '研究者/学习者', developer: '开发者', admin: '管理员' }

async function loadUsers() {
  loading.value = true
  try {
    const res = await api.user.getUsers(filters.value)
    if (res.code === 200) { users.value = res.data.list; total.value = res.data.total }
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

async function toggleStatus(row, newStatus) {
  const action = newStatus === 'disabled' ? '禁用' : '启用'
  await ElMessageBox.confirm(`确定${action}用户 ${row.username}?`, '提示', { type: 'warning' })
  try {
    const res = await api.user.updateUserStatus(row.id, { status: newStatus })
    if (res.code === 200) { ElMessage.success(`${action}成功`); loadUsers() }
  } catch (e) { /* 忽略 */ }
}

onMounted(loadUsers)
</script>

<style lang="scss" scoped>
.filter-row { display: flex; gap: 12px; margin-bottom: 16px; }
</style>
