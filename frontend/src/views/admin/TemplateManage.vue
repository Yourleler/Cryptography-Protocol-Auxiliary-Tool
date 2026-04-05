<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
      <h2 style="font-size:22px;font-weight:700;margin:0;">模板管理</h2>
      <el-button type="primary" @click="openDialog()"><el-icon><Plus /></el-icon> 新增模板</el-button>
    </div>
    <div class="filter-row">
      <el-select v-model="filters.status" placeholder="状态" clearable style="width:120px;" @change="load">
        <el-option label="草稿" value="draft" /><el-option label="待审核" value="pending" /><el-option label="已通过" value="approved" /><el-option label="已拒绝" value="rejected" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="搜索名称" prefix-icon="Search" clearable style="width:220px;" @keyup.enter="load" @clear="load" />
    </div>
    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="名称" show-overflow-tooltip />
      <el-table-column prop="proof_type" label="类型" width="120">
        <template #default="{row}"><el-tag size="small" :class="row.proof_type==='reduction'?'tag-reduction':row.proof_type==='composable'?'tag-composable':'tag-general'">{{ {reduction:'规约证明',composable:'可组合安全',general:'通用'}[row.proof_type] }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{row}"><el-tag :type="row.status==='approved'?'success':row.status==='rejected'?'danger':row.status==='pending'?'warning':'info'" size="small">{{ {draft:'草稿',pending:'待审核',approved:'已通过',rejected:'已拒绝'}[row.status] }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="author_name" label="作者" width="100" />
      <el-table-column prop="usage_count" label="使用次数" width="80" />
      <el-table-column label="操作" width="200">
        <template #default="{row}">
          <el-button text size="small" @click="openDialog(row)">编辑</el-button>
          <el-button v-if="userStore.isAdmin && row.status==='pending'" text size="small" type="success" @click="audit(row,'approve')">通过</el-button>
          <el-button v-if="userStore.isAdmin && row.status==='pending'" text size="small" type="warning" @click="audit(row,'reject')">拒绝</el-button>
          <el-button text size="small" type="danger" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="display:flex;justify-content:flex-end;margin-top:16px;" v-if="total > filters.page_size">
      <el-pagination background layout="prev, pager, next" :total="total" :page-size="filters.page_size" v-model:current-page="filters.page" @current-change="load" />
    </div>

    <el-dialog v-model="dialogVisible" :title="editId ? '编辑模板' : '新增模板'" width="650" destroy-on-close>
      <el-form :model="form" label-position="top">
        <el-form-item label="模板名称" required><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="证明类型" required>
          <el-radio-group v-model="form.proof_type">
            <el-radio label="reduction">规约证明</el-radio><el-radio label="composable">可组合安全</el-radio><el-radio label="general">通用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="分类"><el-input v-model="form.category" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="模板内容" required><el-input v-model="form.content" type="textarea" :rows="8" placeholder="使用 {input} 作为用户输入的占位符" /></el-form-item>
        <el-form-item label="状态" v-if="userStore.isAdmin">
          <el-select v-model="form.status"><el-option label="草稿" value="draft" /><el-option label="待审核" value="pending" /><el-option label="已通过" value="approved" /><el-option label="已拒绝" value="rejected" /></el-select>
        </el-form-item>
        <el-form-item label="当前状态" v-else>
          <el-tag :type="form.status==='approved'?'success':form.status==='rejected'?'danger':form.status==='pending'?'warning':'info'" size="small">
            {{ {draft:'草稿',pending:'待审核',approved:'已通过',rejected:'已拒绝'}[form.status] || '草稿' }}
          </el-tag>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button v-if="!userStore.isAdmin && (!form.status || form.status === 'draft' || form.status === 'rejected')" type="warning" :loading="saving" @click="save('pending')">提交审核</el-button>
        <el-button type="primary" :loading="saving" @click="save()">{{ userStore.isAdmin ? '保存' : '保存草稿' }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import api from '@/api'

const userStore = useUserStore()

const loading = ref(false)
const saving = ref(false)
const list = ref([])
const total = ref(0)
const filters = ref({ status: '', keyword: '', page: 1, page_size: 10 })
const dialogVisible = ref(false)
const editId = ref(null)
const emptyForm = { name: '', description: '', content: '', proof_type: 'general', category: '', status: 'draft' }
const form = ref({ ...emptyForm })

async function load() {
  loading.value = true
  try { const res = await api.prompts.getManageList(filters.value); if (res.code === 200) { list.value = res.data.list; total.value = res.data.total } } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

function openDialog(row) {
  if (row) { editId.value = row.id; api.prompts.getDetail(row.id).then(res => { if (res.code === 200) form.value = { ...res.data } }) }
  else { editId.value = null; form.value = { ...emptyForm } }
  dialogVisible.value = true
}

async function save(overrideStatus) {
  saving.value = true
  try {
    let st = form.value.status
    if (overrideStatus) st = overrideStatus
    else if (!userStore.isAdmin) st = (form.value.status === 'pending' ? 'pending' : 'draft')
    const data = { name: form.value.name, description: form.value.description, content: form.value.content, proof_type: form.value.proof_type, category: form.value.category, status: st }
    if (editId.value) { await api.prompts.update(editId.value, data) } else { await api.prompts.create(data) }
    ElMessage.success('保存成功'); dialogVisible.value = false; load()
  } catch (e) { /* 忽略 */ }
  finally { saving.value = false }
}

async function audit(row, action) {
  try { await api.prompts.audit(row.id, { action }); ElMessage.success('审核完成'); load() } catch (e) { /* 忽略 */ }
}

async function remove(row) {
  await ElMessageBox.confirm('确定删除?', '提示', { type: 'warning' })
  try { await api.prompts.remove(row.id); ElMessage.success('删除成功'); load() } catch (e) { /* 忽略 */ }
}

onMounted(load)
</script>

<style lang="scss" scoped>.filter-row { display: flex; gap: 12px; margin-bottom: 16px; }</style>
