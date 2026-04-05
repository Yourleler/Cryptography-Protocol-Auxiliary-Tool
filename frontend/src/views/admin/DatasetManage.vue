<template>
  <div class="page-container">
    <div class="page-header">
      <h2>数据集管理</h2>
      <p class="page-desc">构建密码学证明训练数据集，支持手动录入、批量导入和内置种子数据</p>
    </div>

    <!-- 数据集列表 -->
    <div v-if="!activeDS" class="datasets-grid">
      <div class="glass-card ds-card" v-for="ds in datasets" :key="ds.id" @click="openDS(ds)">
        <div class="ds-header">
          <h3>{{ ds.name }}</h3>
          <el-dropdown @click.stop trigger="click">
            <el-icon class="more-icon"><MoreFilled /></el-icon>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="removeDS(ds)">删除</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
        <p>{{ ds.description || '暂无描述' }}</p>
        <div class="ds-meta">
          <span>{{ ds.item_count }} 条样本</span>
          <span>{{ ds.creator_name }}</span>
        </div>
      </div>
      <div class="glass-card ds-card ds-add" @click="showCreate = true">
        <el-icon :size="32"><Plus /></el-icon>
        <span>新建数据集</span>
      </div>
    </div>

    <!-- 数据集详情 -->
    <div v-if="activeDS" class="builder-panel">
      <div class="panel-header">
        <el-button text @click="closeDS"><el-icon><ArrowLeft /></el-icon> 返回列表</el-button>
        <h3>{{ activeDS.dataset.name }}</h3>
        <div class="panel-actions">
          <el-button type="success" plain @click="seedData" :loading="seeding">
            <el-icon><MagicStick /></el-icon> 填充种子数据
          </el-button>
          <el-button type="primary" plain @click="showImport = true">
            <el-icon><Upload /></el-icon> 批量导入
          </el-button>
          <el-button type="primary" @click="openAddItem">
            <el-icon><Plus /></el-icon> 添加样本
          </el-button>
        </div>
      </div>

      <!-- 统计 -->
      <div class="stats-bar glass-card">
        <div class="stat-item"><span class="stat-num">{{ activeDS.items.length }}</span><span class="stat-label">总样本</span></div>
        <div class="stat-item"><span class="stat-num">{{ categoryStats.length }}</span><span class="stat-label">类别数</span></div>
        <div class="stat-item"><span class="stat-num">{{ validatedCount }}</span><span class="stat-label">已验证</span></div>
      </div>

      <!-- 样本表格 -->
      <el-table :data="activeDS.items" stripe style="width:100%" empty-text="暂无样本，点击添加或填充种子数据">
        <el-table-column prop="title" label="标题" min-width="160" show-overflow-tooltip />
        <el-table-column prop="category_display" label="类别" width="120">
          <template #default="{row}">
            <el-tag size="small" :type="categoryColor(row.category)">{{ row.category_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="instruction" label="指令/问题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="difficulty" label="难度" width="80" align="center">
          <template #default="{row}">
            <span v-for="i in row.difficulty" :key="i" style="color:#e6a23c;">★</span>
          </template>
        </el-table-column>
        <el-table-column prop="source_paper" label="来源" min-width="120" show-overflow-tooltip />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{row}">
            <el-button size="small" @click="viewItem(row)">查看</el-button>
            <el-button size="small" type="danger" plain @click="removeItem(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 新建数据集对话框 -->
    <el-dialog v-model="showCreate" title="新建数据集" width="480px">
      <el-form label-width="80px">
        <el-form-item label="名称"><el-input v-model="createForm.name" placeholder="如：密码学规约证明数据集v1" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="createForm.description" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="createDS" :loading="creating">创建</el-button>
      </template>
    </el-dialog>

    <!-- 添加样本对话框 -->
    <el-dialog v-model="showAddItem" title="添加训练样本" width="700px" top="5vh">
      <el-form label-width="90px">
        <el-form-item label="标题"><el-input v-model="itemForm.title" placeholder="证明方案名称" /></el-form-item>
        <el-form-item label="类别">
          <el-select v-model="itemForm.category" style="width:100%">
            <el-option v-for="c in categories" :key="c.value" :label="c.label" :value="c.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="指令/问题"><el-input v-model="itemForm.instruction" type="textarea" :rows="3" placeholder="作为模型输入的问题，如：请证明ElGamal加密方案的IND-CPA安全性" /></el-form-item>
        <el-form-item label="上下文"><el-input v-model="itemForm.input_context" type="textarea" :rows="2" placeholder="（可选）方案描述等额外上下文" /></el-form-item>
        <el-form-item label="期望输出"><el-input v-model="itemForm.output" type="textarea" :rows="5" placeholder="完整的证明过程" /></el-form-item>
        <el-form-item label="来源论文"><el-input v-model="itemForm.source_paper" placeholder="论文引用" /></el-form-item>
        <el-form-item label="难度">
          <el-rate v-model="itemForm.difficulty" :max="5" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddItem = false">取消</el-button>
        <el-button type="primary" @click="addItem" :loading="addingItem">保存</el-button>
      </template>
    </el-dialog>

    <!-- 查看样本对话框 -->
    <el-dialog v-model="showView" title="样本详情" width="750px" top="5vh">
      <div v-if="currentItem" class="item-detail">
        <div class="detail-row"><label>标题</label><span>{{ currentItem.title }}</span></div>
        <div class="detail-row"><label>类别</label><el-tag size="small">{{ currentItem.category_display }}</el-tag></div>
        <div class="detail-row"><label>难度</label><span v-for="i in currentItem.difficulty" :key="i" style="color:#e6a23c;">★</span></div>
        <div class="detail-row"><label>来源</label><span>{{ currentItem.source_paper || '-' }}</span></div>
        <div class="detail-section">
          <h4>指令/问题 (Instruction)</h4>
          <pre>{{ currentItem.instruction }}</pre>
        </div>
        <div class="detail-section" v-if="currentItem.input_context">
          <h4>输入上下文 (Input)</h4>
          <pre>{{ currentItem.input_context }}</pre>
        </div>
        <div class="detail-section">
          <h4>期望输出 (Output)</h4>
          <pre>{{ currentItem.output }}</pre>
        </div>
      </div>
    </el-dialog>

    <!-- 批量导入对话框 -->
    <el-dialog v-model="showImport" title="批量导入样本" width="600px">
      <p style="margin-bottom:12px;color:var(--text-secondary);font-size:13px;">
        请粘贴JSON数组格式的数据，每项包含 instruction, output 等字段。
      </p>
      <el-input v-model="importJson" type="textarea" :rows="12" placeholder='[{"title":"...","instruction":"...","output":"...","category":"encryption"}]' />
      <template #footer>
        <el-button @click="showImport = false">取消</el-button>
        <el-button type="primary" @click="doImport" :loading="importing">导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/api'

const datasets = ref([])
const activeDS = ref(null)
const showCreate = ref(false)
const showAddItem = ref(false)
const showView = ref(false)
const showImport = ref(false)
const creating = ref(false)
const seeding = ref(false)
const addingItem = ref(false)
const importing = ref(false)
const currentItem = ref(null)
const importJson = ref('')
const createForm = ref({ name: '', description: '' })
const itemForm = ref({ title: '', category: 'other', instruction: '', input_context: '', output: '', source_paper: '', difficulty: 3 })

const categories = [
  { value: 'reduction', label: '规约证明' },
  { value: 'simulation', label: '模拟证明' },
  { value: 'game_based', label: '基于游戏的证明' },
  { value: 'uc_proof', label: 'UC可组合证明' },
  { value: 'zero_knowledge', label: '零知识证明' },
  { value: 'signature', label: '签名方案证明' },
  { value: 'encryption', label: '加密方案证明' },
  { value: 'commitment', label: '承诺方案证明' },
  { value: 'mpc', label: '多方计算证明' },
  { value: 'other', label: '其他' },
]

const categoryStats = computed(() => {
  if (!activeDS.value) return []
  const cats = new Set(activeDS.value.items.map(i => i.category))
  return [...cats]
})
const validatedCount = computed(() => activeDS.value ? activeDS.value.items.filter(i => i.is_validated).length : 0)

function categoryColor(cat) {
  const map = { encryption: '', signature: 'success', uc_proof: 'warning', zero_knowledge: 'danger', mpc: 'info' }
  return map[cat] || 'info'
}

async function loadDatasets() {
  try {
    const res = await api.datasets.getList()
    if (res.code === 200) datasets.value = res.data
  } catch (e) { /* 忽略 */ }
}

async function createDS() {
  if (!createForm.value.name) return ElMessage.warning('请输入名称')
  creating.value = true
  try {
    const res = await api.datasets.create(createForm.value)
    if (res.code === 200) { ElMessage.success('创建成功'); showCreate.value = false; loadDatasets(); createForm.value = { name: '', description: '' } }
  } catch (e) { ElMessage.error('创建失败') }
  finally { creating.value = false }
}

async function openDS(ds) {
  try {
    const res = await api.datasets.getDetail(ds.id)
    if (res.code === 200) activeDS.value = res.data
  } catch (e) { /* 忽略 */ }
}

function closeDS() { activeDS.value = null; loadDatasets() }

async function removeDS(ds) {
  await ElMessageBox.confirm('确定删除该数据集？', '提示', { type: 'warning' })
  try { await api.datasets.remove(ds.id); ElMessage.success('删除成功'); loadDatasets() } catch (e) { /* 忽略 */ }
}

async function seedData() {
  seeding.value = true
  try {
    const res = await api.datasets.seedData(activeDS.value.dataset.id)
    if (res.code === 200) { ElMessage.success(res.message); openDS(activeDS.value.dataset) }
  } catch (e) { ElMessage.error('填充失败') }
  finally { seeding.value = false }
}

function openAddItem() {
  itemForm.value = { title: '', category: 'other', instruction: '', input_context: '', output: '', source_paper: '', difficulty: 3 }
  showAddItem.value = true
}

async function addItem() {
  if (!itemForm.value.instruction || !itemForm.value.output) return ElMessage.warning('指令和输出不能为空')
  addingItem.value = true
  try {
    const res = await api.datasets.addItem(activeDS.value.dataset.id, itemForm.value)
    if (res.code === 200) { ElMessage.success('添加成功'); showAddItem.value = false; openDS(activeDS.value.dataset) }
  } catch (e) { ElMessage.error('添加失败') }
  finally { addingItem.value = false }
}

async function removeItem(row) {
  await ElMessageBox.confirm('确定删除该样本？', '提示', { type: 'warning' })
  try {
    await api.datasets.removeItem(activeDS.value.dataset.id, row.id)
    ElMessage.success('删除成功')
    openDS(activeDS.value.dataset)
  } catch (e) { /* 忽略 */ }
}

function viewItem(row) { currentItem.value = row; showView.value = true }

async function doImport() {
  let items
  try { items = JSON.parse(importJson.value) } catch (e) { return ElMessage.error('JSON格式错误') }
  if (!Array.isArray(items) || !items.length) return ElMessage.warning('请输入有效数据')
  importing.value = true
  try {
    const res = await api.datasets.importItems(activeDS.value.dataset.id, { items })
    if (res.code === 200) { ElMessage.success(res.message); showImport.value = false; importJson.value = ''; openDS(activeDS.value.dataset) }
  } catch (e) { ElMessage.error('导入失败') }
  finally { importing.value = false }
}

onMounted(loadDatasets)
</script>

<style lang="scss" scoped>
.datasets-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 16px; }
.ds-card { padding: 20px; cursor: pointer; transition: transform .2s;
  &:hover { transform: translateY(-2px); }
  .ds-header { display: flex; justify-content: space-between; align-items: center;
    h3 { font-size: 16px; font-weight: 600; margin: 0; }
    .more-icon { cursor: pointer; color: var(--text-muted); }
  }
  p { font-size: 13px; color: var(--text-secondary); margin: 8px 0 12px; }
  .ds-meta { display: flex; align-items: center; gap: 12px; font-size: 12px; color: var(--text-muted); }
}
.ds-add { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px; min-height: 130px; color: var(--text-muted);
  &:hover { color: var(--primary-color); }
}
.builder-panel {
  .panel-header { display: flex; align-items: center; gap: 16px; margin-bottom: 16px; flex-wrap: wrap;
    h3 { font-size: 18px; font-weight: 600; margin: 0; flex: 1; }
    .panel-actions { display: flex; gap: 8px; }
  }
}
.stats-bar { display: flex; gap: 32px; padding: 16px 24px; margin-bottom: 16px;
  .stat-item { text-align: center;
    .stat-num { display: block; font-size: 22px; font-weight: 700; color: var(--primary-color); }
    .stat-label { font-size: 12px; color: var(--text-muted); }
  }
}
.item-detail {
  .detail-row { display: flex; align-items: center; gap: 12px; margin-bottom: 10px;
    label { font-weight: 600; min-width: 60px; color: var(--text-secondary); font-size: 13px; }
  }
  .detail-section { margin-top: 16px;
    h4 { font-size: 14px; font-weight: 600; margin: 0 0 8px; color: var(--primary-color); }
    pre { background: var(--bg-section, #f5f5f5); padding: 12px; border-radius: 8px; font-size: 13px; line-height: 1.7; white-space: pre-wrap; word-wrap: break-word; max-height: 300px; overflow-y: auto; border: 1px solid var(--border-color, #e5e5e5); }
  }
}
</style>
