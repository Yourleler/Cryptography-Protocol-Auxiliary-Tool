<template>
  <div class="page-container" v-loading="loading">
    <div v-if="caseData" class="case-detail">
      <div class="case-header">
        <el-button text @click="$router.back()"><el-icon><ArrowLeft /></el-icon> 返回</el-button>
        <div class="case-header-content">
          <el-tag size="small" :class="caseData.proof_type === 'reduction' ? 'tag-reduction' : 'tag-composable'">
            {{ caseData.proof_type === 'reduction' ? '规约证明' : '可组合安全证明' }}
          </el-tag>
          <h1>{{ caseData.title }}</h1>
          <div class="case-meta-row">
            <span><el-icon><User /></el-icon> {{ caseData.author_name }}</span>
            <span><el-icon><View /></el-icon> {{ caseData.view_count }} 次浏览</span>
            <span><el-icon><Clock /></el-icon> {{ caseData.created_at?.slice(0, 10) }}</span>
            <el-button v-if="userStore.isLoggedIn" :type="caseData.is_favorited ? 'warning' : 'default'" size="small" round @click="toggleFavorite">
              <el-icon><Star /></el-icon> {{ caseData.is_favorited ? '已收藏' : '收藏' }}
            </el-button>
          </div>
        </div>
      </div>
      <div class="case-body">
        <div class="case-main">
          <div class="content-section" v-if="caseData.description">
            <h3>描述</h3>
            <p>{{ caseData.description }}</p>
          </div>
          <div class="content-section" v-if="caseData.background">
            <h3>证明背景</h3>
            <p>{{ caseData.background }}</p>
          </div>
          <div class="content-section" v-if="caseData.logic_framework">
            <h3>逻辑框架</h3>
            <p>{{ caseData.logic_framework }}</p>
          </div>
          <div class="content-section proof-content">
            <h3>证明内容</h3>
            <pre>{{ caseData.content }}</pre>
          </div>
          <div class="content-section" v-if="caseData.key_points">
            <h3>逻辑要点</h3>
            <p>{{ caseData.key_points }}</p>
          </div>
          <div class="content-section" v-if="caseData.applicable_scenario">
            <h3>适用场景</h3>
            <p>{{ caseData.applicable_scenario }}</p>
          </div>
        </div>
      </div>
      <div class="notes-section" v-if="userStore.isLoggedIn">
        <h3>学习笔记</h3>
        <div class="note-input">
          <el-input v-model="newNote" type="textarea" :rows="3" placeholder="记录你的学习笔记..." />
          <el-button type="primary" @click="addNote" :loading="noteLoading" style="margin-top:8px;">保存笔记</el-button>
        </div>
        <div class="notes-list">
          <div class="note-item" v-for="n in notes" :key="n.id">
            <div class="note-meta"><span>{{ n.username }}</span> <span>{{ n.created_at?.slice(0, 16) }}</span></div>
            <p>{{ n.content }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import api from '@/api'

const route = useRoute()
const userStore = useUserStore()
const loading = ref(false)
const caseData = ref(null)
const notes = ref([])
const newNote = ref('')
const noteLoading = ref(false)

async function loadCase() {
  loading.value = true
  try {
    const res = await api.cases.getPublicDetail(route.params.id)
    if (res.code === 200) caseData.value = res.data
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

async function loadNotes() {
  try {
    const res = await api.notes.getCaseNotes(route.params.id)
    if (res.code === 200) notes.value = res.data
  } catch (e) { /* 忽略 */ }
}

async function toggleFavorite() {
  try {
    if (caseData.value.is_favorited) {
      await api.cases.removeFavorite({ target_type: 'case', target_id: caseData.value.id })
      caseData.value.is_favorited = false
      ElMessage.success('已取消收藏')
    } else {
      await api.cases.addFavorite({ target_type: 'case', target_id: caseData.value.id })
      caseData.value.is_favorited = true
      ElMessage.success('收藏成功')
    }
  } catch (e) { /* 忽略 */ }
}

async function addNote() {
  if (!newNote.value.trim()) return
  noteLoading.value = true
  try {
    const res = await api.notes.create({ case: route.params.id, content: newNote.value })
    if (res.code === 200) { newNote.value = ''; loadNotes(); ElMessage.success('笔记保存成功') }
  } catch (e) { /* 忽略 */ }
  finally { noteLoading.value = false }
}

onMounted(() => { loadCase(); loadNotes() })
</script>

<style lang="scss" scoped>
.case-header { margin-bottom: 32px;
  .case-header-content { margin-top: 16px; }
  h1 { font-size: 28px; font-weight: 700; margin: 12px 0; line-height: 1.3; }
  .case-meta-row { display: flex; align-items: center; gap: 20px; font-size: 14px; color: var(--text-muted);
    span { display: flex; align-items: center; gap: 4px; } }
}
.case-body { margin-bottom: 40px; }
.content-section {
  margin-bottom: 28px;
  h3 { font-size: 18px; font-weight: 600; margin: 0 0 12px; color: var(--text-primary); padding-left: 12px; border-left: 3px solid var(--primary-color); }
  p { font-size: 15px; line-height: 1.8; color: var(--text-secondary); margin: 0; }
}
.proof-content pre {
  background: var(--bg-section); padding: 24px; border-radius: var(--radius-md); border: 1px solid var(--border-color);
  font-size: 14px; line-height: 1.8; white-space: pre-wrap; word-wrap: break-word; font-family: 'Consolas', 'Source Code Pro', monospace;
}
.notes-section {
  border-top: 1px solid var(--border-color); padding-top: 32px;
  h3 { font-size: 20px; font-weight: 600; margin: 0 0 20px; }
}
.note-input { margin-bottom: 24px; }
.note-item {
  padding: 16px; background: var(--bg-section); border-radius: var(--radius-sm); margin-bottom: 12px;
  .note-meta { font-size: 12px; color: var(--text-muted); margin-bottom: 8px; display: flex; gap: 12px; }
  p { font-size: 14px; line-height: 1.6; color: var(--text-secondary); margin: 0; }
}
</style>
