<template>
  <div>
    <h2 style="font-size:22px;font-weight:700;margin:0 0 24px;">审计日志</h2>
    <div class="filter-row">
      <el-input v-model="filters.action" placeholder="搜索操作类型" prefix-icon="Search" clearable style="width:220px;" @keyup.enter="load" @clear="load" />
      <el-button @click="load">查询</el-button>
    </div>
    <el-table :data="logs" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="operator_name" label="操作人" width="100" />
      <el-table-column prop="action" label="操作" width="140" />
      <el-table-column prop="target_type" label="目标类型" width="100" />
      <el-table-column prop="target_id" label="目标ID" width="80" />
      <el-table-column prop="detail" label="详情" show-overflow-tooltip />
      <el-table-column prop="ip_address" label="IP地址" width="130" />
      <el-table-column prop="created_at" label="时间" width="160" />
    </el-table>
    <div style="display:flex;justify-content:flex-end;margin-top:16px;" v-if="total > filters.page_size">
      <el-pagination background layout="prev, pager, next" :total="total" :page-size="filters.page_size" v-model:current-page="filters.page" @current-change="load" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'

const loading = ref(false)
const logs = ref([])
const total = ref(0)
const filters = ref({ action: '', page: 1, page_size: 20 })

async function load() {
  loading.value = true
  try { const res = await api.system.getAuditLogs(filters.value); if (res.code === 200) { logs.value = res.data.list; total.value = res.data.total } } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

onMounted(load)
</script>

<style lang="scss" scoped>
.filter-row { display: flex; gap: 12px; margin-bottom: 16px; }
</style>
