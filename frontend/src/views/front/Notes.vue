<template>
  <div class="page-container">
    <h1 class="section-title">学习笔记</h1>
    <div class="notes-list" v-loading="loading">
      <div class="note-card card-hover" v-for="n in notes" :key="n.id">
        <div class="note-header">
          <router-link :to="`/cases/${n.case}`" class="note-case">{{ n.case_title }}</router-link>
          <span class="note-time">{{ n.updated_at?.slice(0, 16) }}</span>
        </div>
        <div class="note-body" v-if="editingId !== n.id">
          <p>{{ n.content }}</p>
        </div>
        <div class="note-edit" v-else>
          <el-input v-model="editContent" type="textarea" :rows="3" />
        </div>
        <div class="note-actions">
          <template v-if="editingId !== n.id">
            <el-button text size="small" @click="startEdit(n)"><el-icon><Edit /></el-icon> 编辑</el-button>
            <el-button text size="small" type="danger" @click="removeNote(n.id)"><el-icon><Delete /></el-icon> 删除</el-button>
          </template>
          <template v-else>
            <el-button text size="small" type="primary" @click="saveEdit(n.id)">保存</el-button>
            <el-button text size="small" @click="editingId = null">取消</el-button>
          </template>
        </div>
      </div>
      <el-empty v-if="!loading && notes.length === 0" description="暂无笔记" />
    </div>
    <div class="pagination-wrap" v-if="total > 10">
      <el-pagination background layout="prev, pager, next" :total="total" :page-size="10" v-model:current-page="page" @current-change="loadNotes" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const loading = ref(false)
const notes = ref([])
const total = ref(0)
const page = ref(1)
const editingId = ref(null)
const editContent = ref('')

async function loadNotes() {
  loading.value = true
  try {
    const res = await api.notes.getList({ page: page.value, page_size: 10 })
    if (res.code === 200) { notes.value = res.data.list; total.value = res.data.total }
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

function startEdit(n) { editingId.value = n.id; editContent.value = n.content }

async function saveEdit(id) {
  try {
    await api.notes.update(id, { content: editContent.value })
    ElMessage.success('更新成功'); editingId.value = null; loadNotes()
  } catch (e) { /* 忽略 */ }
}

async function removeNote(id) {
  try { await api.notes.remove(id); ElMessage.success('删除成功'); loadNotes() } catch (e) { /* 忽略 */ }
}

onMounted(loadNotes)
</script>

<style lang="scss" scoped>
.notes-list { margin-top: 20px; }
.note-card { padding: 20px; margin-bottom: 16px;
  .note-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;
    .note-case { font-size: 15px; font-weight: 600; color: var(--primary-color); text-decoration: none; }
    .note-time { font-size: 12px; color: var(--text-muted); }
  }
  .note-body p { font-size: 14px; line-height: 1.7; color: var(--text-secondary); margin: 0; }
  .note-actions { margin-top: 12px; display: flex; gap: 8px; }
}
.pagination-wrap { display: flex; justify-content: center; margin-top: 32px; }
</style>
