<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="section-title">提示词模板库</h1>
      <p class="section-subtitle">密码学证明专用提示词模板，快速生成符合场景的证明指令</p>
    </div>
    <div class="filter-bar">
      <el-radio-group v-model="filters.proof_type" @change="loadTemplates">
        <el-radio-button label="">全部</el-radio-button>
        <el-radio-button label="reduction">规约证明</el-radio-button>
        <el-radio-button label="composable">可组合安全证明</el-radio-button>
        <el-radio-button label="general">通用</el-radio-button>
      </el-radio-group>
      <el-input v-model="filters.keyword" placeholder="搜索模板..." prefix-icon="Search" clearable style="width:260px;" @clear="loadTemplates" @keyup.enter="loadTemplates" />
    </div>
    <div class="templates-grid" v-loading="loading">
      <div class="template-card card-hover" v-for="t in templates" :key="t.id" @click="$router.push(`/templates/${t.id}`)">
        <div class="tpl-header">
          <el-tag size="small" :class="t.proof_type === 'reduction' ? 'tag-reduction' : t.proof_type === 'composable' ? 'tag-composable' : 'tag-general'">
            {{ t.proof_type === 'reduction' ? '规约证明' : t.proof_type === 'composable' ? '可组合安全' : '通用' }}
          </el-tag>
          <span class="usage-count"><el-icon><DataLine /></el-icon> {{ t.usage_count }} 次使用</span>
        </div>
        <h3>{{ t.name }}</h3>
        <p>{{ t.description }}</p>
        <div class="tpl-meta">
          <span><el-icon><User /></el-icon> {{ t.author_name }}</span>
        </div>
      </div>
    </div>
    <div class="empty-state" v-if="!loading && templates.length === 0">
      <el-empty description="暂无模板" />
    </div>
    <div class="pagination-wrap" v-if="total > filters.page_size">
      <el-pagination background layout="prev, pager, next" :total="total" :page-size="filters.page_size" v-model:current-page="filters.page" @current-change="loadTemplates" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'

const loading = ref(false)
const templates = ref([])
const total = ref(0)
const filters = ref({ proof_type: '', keyword: '', page: 1, page_size: 9 })

async function loadTemplates() {
  loading.value = true
  try {
    const res = await api.prompts.getPublicList(filters.value)
    if (res.code === 200) { templates.value = res.data.list; total.value = res.data.total }
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

onMounted(loadTemplates)
</script>

<style lang="scss" scoped>
.page-header { margin-bottom: 32px; }
.filter-bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 12px; }
.templates-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }
.template-card {
  padding: 24px; cursor: pointer;
  .tpl-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;
    .usage-count { font-size: 12px; color: var(--text-muted); display: flex; align-items: center; gap: 4px; } }
  h3 { font-size: 16px; font-weight: 600; margin: 0 0 10px; color: var(--text-primary); }
  p { font-size: 13px; color: var(--text-secondary); line-height: 1.6; margin: 0 0 14px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .tpl-meta { font-size: 12px; color: var(--text-muted); span { display: flex; align-items: center; gap: 4px; } }
}
.pagination-wrap { display: flex; justify-content: center; margin-top: 40px; }
</style>
