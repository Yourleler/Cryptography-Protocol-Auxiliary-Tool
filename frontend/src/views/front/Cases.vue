<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="section-title">证明案例库</h1>
      <p class="section-subtitle">浏览经典密码学规约证明与可组合安全证明案例</p>
    </div>
    <div class="filter-bar">
      <el-radio-group v-model="filters.proof_type" @change="loadCases">
        <el-radio-button label="">全部</el-radio-button>
        <el-radio-button label="reduction">规约证明</el-radio-button>
        <el-radio-button label="composable">可组合安全证明</el-radio-button>
      </el-radio-group>
      <div class="search-group">
        <el-input v-model="filters.keyword" :placeholder="useSemanticSearch ? '输入语义描述进行智能搜索...' : '搜索案例...'" prefix-icon="Search" clearable style="width:300px;" @clear="loadCases" @keyup.enter="doSearch" />
        <el-switch v-model="useSemanticSearch" active-text="语义搜索" inactive-text="" style="margin-left:8px;" />
      </div>
    </div>

    <!-- 语义搜索结果提示 -->
    <div class="semantic-hint" v-if="isSemanticResult">
      <el-tag type="success" size="small">语义搜索</el-tag>
      <span>基于RAG向量检索，按相关度排序</span>
      <el-button text size="small" @click="clearSemantic">返回普通列表</el-button>
    </div>

    <div class="cases-grid" v-loading="loading">
      <div class="case-card card-hover" v-for="c in cases" :key="c.id" @click="$router.push(`/cases/${c.id}`)">
        <div class="case-type">
          <el-tag size="small" :class="c.proof_type === 'reduction' ? 'tag-reduction' : 'tag-composable'">
            {{ c.proof_type === 'reduction' ? '规约证明' : '可组合安全证明' }}
          </el-tag>
          <el-tag v-if="c.score" size="small" type="info" style="margin-left:6px;">相似度 {{ (c.score * 100).toFixed(1) }}%</el-tag>
        </div>
        <h3 class="case-title">{{ c.title }}</h3>
        <p class="case-desc">{{ c.description }}</p>
        <div class="case-meta">
          <span v-if="c.author_name"><el-icon><User /></el-icon> {{ c.author_name }}</span>
          <span v-if="c.view_count !== undefined"><el-icon><View /></el-icon> {{ c.view_count }}</span>
          <span v-if="c.created_at"><el-icon><Clock /></el-icon> {{ c.created_at?.slice(0, 10) }}</span>
        </div>
      </div>
    </div>
    <div class="empty-state" v-if="!loading && cases.length === 0">
      <el-empty :description="useSemanticSearch ? '未找到相关案例，请尝试其他描述' : '暂无案例'" />
    </div>
    <div class="pagination-wrap" v-if="!isSemanticResult && total > filters.page_size">
      <el-pagination background layout="prev, pager, next" :total="total" :page-size="filters.page_size" v-model:current-page="filters.page" @current-change="loadCases" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const loading = ref(false)
const cases = ref([])
const total = ref(0)
const filters = ref({ proof_type: '', keyword: '', page: 1, page_size: 9 })
const useSemanticSearch = ref(false)
const isSemanticResult = ref(false)

async function loadCases() {
  isSemanticResult.value = false
  loading.value = true
  try {
    const res = await api.cases.getPublicList(filters.value)
    if (res.code === 200) { cases.value = res.data.list; total.value = res.data.total }
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

async function doSemanticSearch() {
  if (!filters.value.keyword.trim()) { loadCases(); return }
  loading.value = true
  try {
    const res = await api.system.semanticSearch({ q: filters.value.keyword, type: 'cases', top_k: 9 })
    if (res.code === 200) {
      cases.value = res.data
      total.value = res.data.length
      isSemanticResult.value = true
    }
  } catch (e) {
    ElMessage.warning('语义搜索暂不可用，已切换为关键词搜索')
    loadCases()
  }
  finally { loading.value = false }
}

function doSearch() {
  if (useSemanticSearch.value && filters.value.keyword.trim()) {
    doSemanticSearch()
  } else {
    loadCases()
  }
}

function clearSemantic() {
  isSemanticResult.value = false
  filters.value.keyword = ''
  loadCases()
}

onMounted(loadCases)
</script>

<style lang="scss" scoped>
.page-header { margin-bottom: 32px; }
.filter-bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 12px; }
.search-group { display: flex; align-items: center; }
.semantic-hint { display: flex; align-items: center; gap: 8px; margin-bottom: 16px; font-size: 13px; color: var(--text-secondary); }
.cases-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }
.case-card {
  padding: 24px; cursor: pointer;
  .case-type { margin-bottom: 12px; }
  .case-title { font-size: 16px; font-weight: 600; margin: 0 0 10px; line-height: 1.4; color: var(--text-primary); }
  .case-desc { font-size: 13px; color: var(--text-secondary); line-height: 1.6; margin: 0 0 16px; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
  .case-meta { display: flex; gap: 16px; font-size: 12px; color: var(--text-muted); span { display: flex; align-items: center; gap: 4px; } }
}
.pagination-wrap { display: flex; justify-content: center; margin-top: 40px; }
</style>
