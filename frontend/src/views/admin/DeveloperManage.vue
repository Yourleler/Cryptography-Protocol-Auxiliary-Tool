<template>
  <div>
    <h2 style="font-size:22px;font-weight:700;margin:0 0 24px;">开发者审核</h2>
    <el-select v-model="statusFilter" placeholder="状态筛选" clearable style="width:140px;margin-bottom:16px;" @change="loadApps">
      <el-option label="待审核" value="pending" /><el-option label="已通过" value="approved" /><el-option label="已拒绝" value="rejected" />
    </el-select>
    <el-table :data="apps" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="user_name" label="申请人" width="120" />
      <el-table-column prop="qualification" label="资质描述" show-overflow-tooltip />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{row}">
          <el-tag :type="row.status==='approved'?'success':row.status==='rejected'?'danger':'warning'" size="small">
            {{ row.status==='pending'?'待审核':row.status==='approved'?'已通过':'已拒绝' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="申请时间" width="120">
        <template #default="{row}">{{ row.created_at?.slice(0,10) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="{row}">
          <template v-if="row.status === 'pending'">
            <el-button type="success" text size="small" @click="review(row, 'approve')">通过</el-button>
            <el-button type="danger" text size="small" @click="review(row, 'reject')">拒绝</el-button>
          </template>
          <span v-else style="font-size:12px;color:var(--text-muted);">{{ row.reviewer_name ? `审核人: ${row.reviewer_name}` : '-' }}</span>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/api'

const loading = ref(false)
const apps = ref([])
const statusFilter = ref('')

async function loadApps() {
  loading.value = true
  try {
    const res = await api.user.getDevApplications({ status: statusFilter.value })
    if (res.code === 200) apps.value = res.data.list
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

async function review(row, action) {
  const label = action === 'approve' ? '通过' : '拒绝'
  const { value: comment } = await ElMessageBox.prompt(`请输入审核意见（${label}）`, '审核', { inputType: 'textarea' })
  try {
    const res = await api.user.reviewApplication(row.id, { action, comment })
    if (res.code === 200) { ElMessage.success('审核完成'); loadApps() }
  } catch (e) { /* 忽略 */ }
}

onMounted(loadApps)
</script>
