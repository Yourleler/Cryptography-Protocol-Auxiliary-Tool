<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
      <h2 style="font-size:22px;font-weight:700;margin:0;">案例管理</h2>
      <el-button type="primary" @click="openDialog()"><el-icon><Plus /></el-icon> 新增案例</el-button>
    </div>
    <div class="filter-row">
      <el-select v-model="filters.status" placeholder="状态" clearable style="width:120px;" @change="loadCases">
        <el-option label="草稿" value="draft" /><el-option label="待审核" value="pending" /><el-option label="已通过" value="approved" /><el-option label="已拒绝" value="rejected" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="搜索标题" prefix-icon="Search" clearable style="width:220px;" @keyup.enter="loadCases" @clear="loadCases" />
    </div>
    <el-table :data="cases" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="title" label="标题" show-overflow-tooltip />
      <el-table-column prop="proof_type" label="类型" width="120">
        <template #default="{row}"><el-tag size="small" :class="row.proof_type==='reduction'?'tag-reduction':'tag-composable'">{{ row.proof_type==='reduction'?'规约证明':'可组合安全' }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{row}">
          <el-tag :type="row.status==='approved'?'success':row.status==='rejected'?'danger':row.status==='pending'?'warning':'info'" size="small">
            {{ {draft:'草稿',pending:'待审核',approved:'已通过',rejected:'已拒绝'}[row.status] }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="author_name" label="作者" width="100" />
      <el-table-column prop="view_count" label="浏览" width="70" />
      <el-table-column prop="created_at" label="创建时间" width="110"><template #default="{row}">{{ row.created_at?.slice(0,10) }}</template></el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{row}">
          <el-button text size="small" @click="openDialog(row)">编辑</el-button>
          <el-button v-if="userStore.isAdmin && row.status==='pending'" text size="small" type="success" @click="auditCase(row,'approve')">通过</el-button>
          <el-button v-if="userStore.isAdmin && row.status==='pending'" text size="small" type="warning" @click="auditCase(row,'reject')">拒绝</el-button>
          <el-button text size="small" type="danger" @click="removeCase(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div style="display:flex;justify-content:flex-end;margin-top:16px;" v-if="total > filters.page_size">
      <el-pagination background layout="prev, pager, next" :total="total" :page-size="filters.page_size" v-model:current-page="filters.page" @current-change="loadCases" />
    </div>

    <el-dialog v-model="dialogVisible" :title="editId ? '编辑案例' : '新增案例'" width="700" destroy-on-close>
      <el-form :model="form" label-position="top">
        <el-form-item label="标题" required><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="证明类型" required>
          <el-radio-group v-model="form.proof_type">
            <el-radio label="reduction">规约证明</el-radio><el-radio label="composable">可组合安全证明</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="证明背景"><el-input v-model="form.background" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="逻辑框架"><el-input v-model="form.logic_framework" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="证明内容" required><el-input v-model="form.content" type="textarea" :rows="6" /></el-form-item>
        <el-form-item label="逻辑要点"><el-input v-model="form.key_points" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="适用场景"><el-input v-model="form.applicable_scenario" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="封面图片">
          <el-upload :show-file-list="false" :before-upload="handleCoverUpload" accept="image/*">
            <img v-if="coverPreview" :src="coverPreview" style="max-width:200px;max-height:120px;border-radius:8px;cursor:pointer;" />
            <el-button v-else size="small">选择图片</el-button>
          </el-upload>
        </el-form-item>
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
        <el-button v-if="!userStore.isAdmin && (!form.status || form.status === 'draft' || form.status === 'rejected')" type="warning" :loading="saving" @click="saveCase('pending')">提交审核</el-button>
        <el-button type="primary" :loading="saving" @click="saveCase()">{{ userStore.isAdmin ? '保存' : '保存草稿' }}</el-button>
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
const cases = ref([])
const total = ref(0)
const filters = ref({ status: '', keyword: '', page: 1, page_size: 10 })
const dialogVisible = ref(false)
const editId = ref(null)
const emptyForm = { title: '', description: '', content: '', proof_type: 'reduction', background: '', logic_framework: '', applicable_scenario: '', key_points: '', status: 'draft' }
const form = ref({ ...emptyForm })
const coverFile = ref(null)
const coverPreview = ref('')

async function loadCases() {
  loading.value = true
  try { const res = await api.cases.getManageList(filters.value); if (res.code === 200) { cases.value = res.data.list; total.value = res.data.total } } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

function openDialog(row) {
  coverFile.value = null
  coverPreview.value = ''
  if (row) {
    editId.value = row.id
    api.cases.getDetail(row.id).then(res => {
      if (res.code === 200) {
        form.value = { ...res.data }
        coverPreview.value = res.data.cover_image || ''
      }
    })
  } else { editId.value = null; form.value = { ...emptyForm } }
  dialogVisible.value = true
}

function handleCoverUpload(file) {
  coverFile.value = file
  coverPreview.value = URL.createObjectURL(file)
  return false
}

async function saveCase(overrideStatus) {
  saving.value = true
  try {
    const fd = new FormData()
    const skipKeys = new Set(['id', 'author', 'author_name', 'is_favorited', 'cover_image', 'view_count', 'created_at', 'updated_at'])
    if (coverFile.value) fd.append('cover_image', coverFile.value)
    Object.entries(form.value).forEach(([k, v]) => { if (v !== null && v !== undefined && !skipKeys.has(k)) fd.append(k, v) })
    if (overrideStatus) fd.set('status', overrideStatus)
    else if (!userStore.isAdmin) fd.set('status', form.value.status === 'pending' ? 'pending' : 'draft')
    if (editId.value) { await api.cases.update(editId.value, fd) } else { await api.cases.create(fd) }
    ElMessage.success('保存成功'); dialogVisible.value = false; loadCases()
  } catch (e) { /* 忽略 */ }
  finally { saving.value = false }
}

async function auditCase(row, action) {
  try { await api.cases.audit(row.id, { action }); ElMessage.success('审核完成'); loadCases() } catch (e) { /* 忽略 */ }
}

async function removeCase(row) {
  await ElMessageBox.confirm('确定删除该案例?', '提示', { type: 'warning' })
  try { await api.cases.remove(row.id); ElMessage.success('删除成功'); loadCases() } catch (e) { /* 忽略 */ }
}

onMounted(loadCases)
</script>

<style lang="scss" scoped>
.filter-row { display: flex; gap: 12px; margin-bottom: 16px; }
</style>
