<template>
  <div class="page-container" v-loading="loading">
    <div v-if="tpl" class="tpl-detail">
      <el-button text @click="$router.back()"><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <div class="tpl-header">
        <el-tag :class="tpl.proof_type === 'reduction' ? 'tag-reduction' : tpl.proof_type === 'composable' ? 'tag-composable' : 'tag-general'">
          {{ tpl.proof_type === 'reduction' ? '规约证明' : tpl.proof_type === 'composable' ? '可组合安全' : '通用' }}
        </el-tag>
        <h1>{{ tpl.name }}</h1>
        <div class="tpl-meta-row">
          <span><el-icon><User /></el-icon> {{ tpl.author_name }}</span>
          <span><el-icon><DataLine /></el-icon> {{ tpl.usage_count }} 次使用</span>
          <span v-if="tpl.avg_score"><el-icon><Star /></el-icon> {{ tpl.avg_score }} 分</span>
        </div>
      </div>
      <div class="content-section"><h3>模板描述</h3><p>{{ tpl.description }}</p></div>
      <div class="content-section"><h3>模板内容</h3><pre>{{ tpl.content }}</pre></div>
      <div class="action-row">
        <el-button type="primary" @click="useTemplate">使用此模板生成证明</el-button>
        <el-button v-if="userStore.isLoggedIn" @click="toggleFav">
          <el-icon><Star /></el-icon> {{ isFav ? '已收藏' : '收藏' }}
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import api from '@/api'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)
const tpl = ref(null)
const isFav = ref(false)

async function loadTemplate() {
  loading.value = true
  try {
    const res = await api.prompts.getPublicDetail(route.params.id)
    if (res.code === 200) tpl.value = res.data
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

function useTemplate() {
  router.push({ path: '/proof-assistant', query: { template: route.params.id } })
}

async function toggleFav() {
  try {
    if (isFav.value) {
      await api.cases.removeFavorite({ target_type: 'template', target_id: tpl.value.id })
      isFav.value = false; ElMessage.success('已取消收藏')
    } else {
      await api.cases.addFavorite({ target_type: 'template', target_id: tpl.value.id })
      isFav.value = true; ElMessage.success('收藏成功')
    }
  } catch (e) { /* 忽略 */ }
}

onMounted(loadTemplate)
</script>

<style lang="scss" scoped>
.tpl-header { margin: 16px 0 28px;
  h1 { font-size: 26px; font-weight: 700; margin: 12px 0; }
  .tpl-meta-row { display: flex; gap: 20px; font-size: 14px; color: var(--text-muted); span { display: flex; align-items: center; gap: 4px; } }
}
.content-section { margin-bottom: 28px;
  h3 { font-size: 18px; font-weight: 600; margin: 0 0 12px; padding-left: 12px; border-left: 3px solid var(--primary-color); }
  p { font-size: 15px; line-height: 1.8; color: var(--text-secondary); margin: 0; }
  pre { background: var(--bg-section); padding: 24px; border-radius: var(--radius-md); border: 1px solid var(--border-color);
    font-size: 14px; line-height: 1.8; white-space: pre-wrap; word-wrap: break-word; }
}
.action-row { display: flex; gap: 12px; margin-top: 24px; }
</style>
