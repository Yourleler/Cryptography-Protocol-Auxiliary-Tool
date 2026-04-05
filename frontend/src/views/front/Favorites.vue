<template>
  <div class="page-container">
    <h1 class="section-title">我的收藏</h1>
    <el-tabs v-model="activeTab" @tab-change="loadFavorites">
      <el-tab-pane label="收藏案例" name="case" />
      <el-tab-pane label="收藏模板" name="template" />
    </el-tabs>
    <div class="fav-list" v-loading="loading">
      <div class="fav-item card-hover" v-for="f in favorites" :key="f.id" @click="goDetail(f)">
        <div class="fav-info">
          <h3>{{ f.title || '未知' }}</h3>
          <p>{{ f.description || '' }}</p>
        </div>
        <el-button type="danger" text size="small" @click.stop="removeFav(f)">取消收藏</el-button>
      </div>
      <el-empty v-if="!loading && favorites.length === 0" description="暂无收藏" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '@/api'

const router = useRouter()
const activeTab = ref('case')
const loading = ref(false)
const favorites = ref([])

async function loadFavorites() {
  loading.value = true
  try {
    const res = await api.cases.getFavorites({ target_type: activeTab.value })
    if (res.code === 200) favorites.value = res.data
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

function goDetail(f) {
  if (f.target_type === 'case') router.push(`/cases/${f.target_id}`)
  else router.push(`/templates/${f.target_id}`)
}

async function removeFav(f) {
  try {
    await api.cases.removeFavorite({ target_type: f.target_type, target_id: f.target_id })
    ElMessage.success('已取消收藏')
    loadFavorites()
  } catch (e) { /* 忽略 */ }
}

onMounted(loadFavorites)
</script>

<style lang="scss" scoped>
.fav-list { margin-top: 16px; }
.fav-item { display: flex; justify-content: space-between; align-items: center; padding: 20px; margin-bottom: 12px; cursor: pointer;
  .fav-info { flex: 1;
    h3 { font-size: 16px; font-weight: 600; margin: 0 0 6px; }
    p { font-size: 13px; color: var(--text-secondary); margin: 0; }
  }
}
</style>
