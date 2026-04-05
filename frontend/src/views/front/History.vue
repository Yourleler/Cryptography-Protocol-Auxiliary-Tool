<template>
  <div class="page-container">
    <h1 class="section-title">历史记录</h1>
    <el-tabs v-model="activeTab" @tab-change="loadData">
      <el-tab-pane label="证明生成记录" name="generation" />
      <el-tab-pane label="逻辑校验记录" name="validation" />
    </el-tabs>
    <div class="history-list" v-loading="loading">
      <template v-if="activeTab === 'generation'">
        <div class="history-card card-hover" v-for="g in generations" :key="g.id">
          <div class="history-header">
            <el-tag size="small" :type="g.status === 'completed' ? 'success' : g.status === 'failed' ? 'danger' : 'warning'">
              {{ g.status === 'completed' ? '已完成' : g.status === 'failed' ? '失败' : '处理中' }}
            </el-tag>
            <span class="history-time">{{ g.created_at }}</span>
          </div>
          <div class="history-input"><strong>输入:</strong> {{ g.input_text?.slice(0, 200) }}{{ g.input_text?.length > 200 ? '...' : '' }}</div>
          <div class="history-output" v-if="g.output_text"><strong>输出:</strong> {{ g.output_text?.slice(0, 300) }}{{ g.output_text?.length > 300 ? '...' : '' }}</div>
          <div class="history-meta">
            <span v-if="g.template_name">模板: {{ g.template_name }}</span>
            <span>模型: {{ g.model_name }}</span>
          </div>
        </div>
      </template>
      <template v-else>
        <div class="history-card card-hover" v-for="v in validations" :key="v.id">
          <div class="history-header">
            <el-tag size="small" :type="v.result === 'pass' ? 'success' : 'warning'">
              {{ v.result === 'pass' ? '通过' : '存在问题' }}
            </el-tag>
            <span class="history-time">{{ v.created_at }}</span>
          </div>
          <div class="history-input"><strong>输入证明:</strong> {{ v.input_proof?.slice(0, 200) }}...</div>
          <div class="history-output" v-if="v.issues_found"><strong>校验结果:</strong> {{ v.issues_found?.slice(0, 300) }}...</div>
        </div>
      </template>
      <el-empty v-if="!loading && (activeTab === 'generation' ? generations : validations).length === 0" description="暂无记录" />
    </div>
    <div class="pagination-wrap" v-if="total > 10">
      <el-pagination background layout="prev, pager, next" :total="total" :page-size="10" v-model:current-page="page" @current-change="loadData" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'

const activeTab = ref('generation')
const loading = ref(false)
const generations = ref([])
const validations = ref([])
const total = ref(0)
const page = ref(1)

async function loadData() {
  loading.value = true
  try {
    if (activeTab.value === 'generation') {
      const res = await api.proofs.getHistory({ page: page.value, page_size: 10 })
      if (res.code === 200) { generations.value = res.data.list; total.value = res.data.total }
    } else {
      const res = await api.proofs.getValidations({ page: page.value, page_size: 10 })
      if (res.code === 200) { validations.value = res.data.list; total.value = res.data.total }
    }
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

onMounted(loadData)
</script>

<style lang="scss" scoped>
.history-list { margin-top: 16px; }
.history-card { padding: 20px; margin-bottom: 16px;
  .history-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;
    .history-time { font-size: 12px; color: var(--text-muted); } }
  .history-input, .history-output { font-size: 14px; line-height: 1.6; color: var(--text-secondary); margin-bottom: 8px;
    strong { color: var(--text-primary); } }
  .history-meta { font-size: 12px; color: var(--text-muted); display: flex; gap: 16px; }
}
.pagination-wrap { display: flex; justify-content: center; margin-top: 32px; }
</style>
