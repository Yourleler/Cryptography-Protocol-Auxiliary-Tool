<template>
  <div class="page-container">
    <div class="page-header">
      <h2>模型训练</h2>
      <p class="page-desc">基于密码学数据集微调Embedding模型，提升RAG检索精度，结合大模型实现更专业的证明生成</p>
    </div>

    <!-- 训练流程说明 -->
    <div class="flow-card glass-card">
      <div class="flow-steps">
        <div class="flow-step">
          <div class="step-icon">1</div>
          <div class="step-text"><strong>构建数据集</strong><span>收集密码学证明数据</span></div>
        </div>
        <div class="flow-arrow">→</div>
        <div class="flow-step">
          <div class="step-icon active">2</div>
          <div class="step-text"><strong>微调训练</strong><span>Embedding模型微调</span></div>
        </div>
        <div class="flow-arrow">→</div>
        <div class="flow-step">
          <div class="step-icon">3</div>
          <div class="step-text"><strong>RAG检索增强</strong><span>用微调模型重建索引</span></div>
        </div>
        <div class="flow-arrow">→</div>
        <div class="flow-step">
          <div class="step-icon">4</div>
          <div class="step-text"><strong>大模型融合</strong><span>检索结果+LLM生成</span></div>
        </div>
      </div>
    </div>

    <!-- 操作区 -->
    <div class="action-bar">
      <el-button type="primary" @click="showCreateJob = true"><el-icon><Plus /></el-icon> 新建训练任务</el-button>
      <el-button @click="loadJobs" :loading="loading"><el-icon><Refresh /></el-icon> 刷新</el-button>
    </div>

    <!-- 训练任务列表 -->
    <div class="jobs-grid">
      <div class="glass-card job-card" v-for="job in jobs" :key="job.id">
        <div class="job-header">
          <h3>{{ job.name }}</h3>
          <el-tag :type="statusType(job.status)" size="small">{{ job.status_display }}</el-tag>
        </div>
        <div class="job-info">
          <div class="info-row"><span class="info-label">模型类型</span><span>{{ job.model_type_display }}</span></div>
          <div class="info-row"><span class="info-label">基座模型</span><span class="mono">{{ job.base_model }}</span></div>
          <div class="info-row"><span class="info-label">训练数据集</span><span>{{ job.dataset_name }}</span></div>
          <div class="info-row"><span class="info-label">训练参数</span><span>epochs={{ job.epochs }}, bs={{ job.batch_size }}, lr={{ job.learning_rate }}</span></div>
        </div>

        <!-- 训练进度 -->
        <div class="job-progress" v-if="['preparing','training'].includes(job.status)">
          <div class="progress-info">
            <span>Epoch {{ job.current_epoch }} / {{ job.epochs }}</span>
            <span v-if="job.train_loss">Loss: {{ job.train_loss.toFixed(4) }}</span>
          </div>
          <el-progress :percentage="Math.round(job.current_epoch / job.epochs * 100)" :stroke-width="12" status="warning" />
          <div class="progress-hint" v-if="job.error_message">{{ job.error_message }}</div>
        </div>

        <!-- 完成结果 -->
        <div class="job-result" v-if="job.status === 'completed'">
          <div class="result-row"><span>评估分数</span><strong style="color:var(--success-color,#67c23a)">{{ (job.eval_score * 100).toFixed(1) }}%</strong></div>
          <div class="result-row"><span>训练样本</span><strong>{{ job.train_samples }}</strong></div>
          <div class="result-row"><span>完成时间</span><span>{{ formatTime(job.finished_at) }}</span></div>
        </div>

        <!-- 失败信息 -->
        <div class="job-error" v-if="job.status === 'failed' && job.error_message">
          <el-alert :title="job.error_message" type="error" :closable="false" show-icon />
        </div>

        <!-- 操作按钮 -->
        <div class="job-actions">
          <el-button v-if="['pending','failed'].includes(job.status)" type="primary" size="small" @click="startJob(job)" :loading="startingId === job.id">
            <el-icon><VideoPlay /></el-icon> 开始训练
          </el-button>
          <el-button size="small" type="danger" plain @click="removeJob(job)">删除</el-button>
        </div>
      </div>
    </div>

    <el-empty v-if="!loading && !jobs.length" description="暂无训练任务，点击上方按钮创建" />

    <!-- 创建训练任务对话框 -->
    <el-dialog v-model="showCreateJob" title="新建训练任务" width="520px">
      <el-form label-width="100px">
        <el-form-item label="任务名称"><el-input v-model="jobForm.name" placeholder="如：Embedding微调v1" /></el-form-item>
        <el-form-item label="模型类型">
          <el-select v-model="jobForm.model_type" style="width:100%">
            <el-option label="Embedding微调" value="embedding" />
          </el-select>
        </el-form-item>
        <el-form-item label="基座模型">
          <el-select v-model="jobForm.base_model" style="width:100%">
            <el-option label="paraphrase-multilingual-MiniLM-L12-v2 (推荐)" value="paraphrase-multilingual-MiniLM-L12-v2" />
            <el-option label="all-MiniLM-L6-v2 (轻量)" value="all-MiniLM-L6-v2" />
          </el-select>
        </el-form-item>
        <el-form-item label="训练数据集">
          <el-select v-model="jobForm.dataset" style="width:100%" placeholder="选择数据集">
            <el-option v-for="ds in datasetOptions" :key="ds.id" :label="`${ds.name} (${ds.item_count}条)`" :value="ds.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="训练轮数"><el-input-number v-model="jobForm.epochs" :min="1" :max="20" /></el-form-item>
        <el-form-item label="批次大小"><el-input-number v-model="jobForm.batch_size" :min="4" :max="64" :step="4" /></el-form-item>
        <el-form-item label="学习率"><el-input-number v-model="jobForm.learning_rate" :min="0.000001" :max="0.01" :step="0.00001" :precision="6" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateJob = false">取消</el-button>
        <el-button type="primary" @click="createJob" :loading="creatingJob">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/api'

const jobs = ref([])
const loading = ref(false)
const showCreateJob = ref(false)
const creatingJob = ref(false)
const startingId = ref(null)
const datasetOptions = ref([])
let pollTimer = null

const jobForm = ref({
  name: '', model_type: 'embedding',
  base_model: 'paraphrase-multilingual-MiniLM-L12-v2',
  dataset: null, epochs: 3, batch_size: 16, learning_rate: 2e-5,
})

function statusType(s) {
  return { pending: 'info', preparing: 'warning', training: 'warning', completed: 'success', failed: 'danger' }[s] || 'info'
}

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

async function loadJobs() {
  loading.value = true
  try {
    const res = await api.datasets.getTrainingJobs()
    if (res.code === 200) jobs.value = res.data
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
}

async function loadDatasets() {
  try {
    const res = await api.datasets.getList()
    if (res.code === 200) datasetOptions.value = res.data
  } catch (e) { /* 忽略 */ }
}

async function createJob() {
  if (!jobForm.value.name || !jobForm.value.dataset) return ElMessage.warning('请填写名称并选择数据集')
  creatingJob.value = true
  try {
    const res = await api.datasets.createTrainingJob(jobForm.value)
    if (res.code === 200) {
      ElMessage.success('创建成功')
      showCreateJob.value = false
      loadJobs()
    }
  } catch (e) { ElMessage.error('创建失败') }
  finally { creatingJob.value = false }
}

async function startJob(job) {
  startingId.value = job.id
  try {
    const res = await api.datasets.startTraining(job.id)
    if (res.code === 200) {
      ElMessage.success(res.message)
      startPoll()
      loadJobs()
    } else {
      ElMessage.warning(res.message)
    }
  } catch (e) { ElMessage.error(e.response?.data?.message || '启动失败') }
  finally { startingId.value = null }
}

async function removeJob(job) {
  await ElMessageBox.confirm('确定删除该训练任务？', '提示', { type: 'warning' })
  try { await api.datasets.removeTrainingJob(job.id); ElMessage.success('删除成功'); loadJobs() } catch (e) { /* 忽略 */ }
}

function startPoll() {
  if (pollTimer) return
  pollTimer = setInterval(async () => {
    await loadJobs()
    const hasRunning = jobs.value.some(j => ['preparing', 'training'].includes(j.status))
    if (!hasRunning) { clearInterval(pollTimer); pollTimer = null }
  }, 3000)
}

onMounted(() => { loadJobs(); loadDatasets() })
onUnmounted(() => { if (pollTimer) { clearInterval(pollTimer); pollTimer = null } })
</script>

<style lang="scss" scoped>
.flow-card { padding: 20px; margin-bottom: 20px;
  .flow-steps { display: flex; align-items: center; justify-content: center; gap: 12px; flex-wrap: wrap; }
  .flow-step { display: flex; align-items: center; gap: 10px;
    .step-icon { width: 32px; height: 32px; border-radius: 50%; background: var(--bg-section, #f0f0f0); display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 14px; color: var(--text-muted);
      &.active { background: var(--primary-color); color: #fff; }
    }
    .step-text { display: flex; flex-direction: column;
      strong { font-size: 14px; }
      span { font-size: 11px; color: var(--text-muted); }
    }
  }
  .flow-arrow { font-size: 18px; color: var(--text-muted); font-weight: 600; }
}
.action-bar { display: flex; gap: 8px; margin-bottom: 16px; }
.jobs-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 16px; }
.job-card { padding: 20px;
  .job-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;
    h3 { font-size: 16px; font-weight: 600; margin: 0; }
  }
  .job-info { margin-bottom: 14px;
    .info-row { display: flex; justify-content: space-between; padding: 4px 0; font-size: 13px;
      .info-label { color: var(--text-muted); }
      .mono { font-family: monospace; font-size: 12px; }
    }
  }
  .job-progress { margin-bottom: 14px;
    .progress-info { display: flex; justify-content: space-between; font-size: 12px; color: var(--text-secondary); margin-bottom: 6px; }
    .progress-hint { font-size: 11px; color: var(--text-muted); margin-top: 6px; font-style: italic; }
  }
  .job-result { display: flex; gap: 20px; margin-bottom: 14px; padding: 10px; background: var(--bg-section, #f9f9f9); border-radius: 8px;
    .result-row { display: flex; flex-direction: column; align-items: center; font-size: 12px; gap: 2px;
      strong { font-size: 16px; }
    }
  }
  .job-error { margin-bottom: 14px; }
  .job-actions { display: flex; gap: 8px; }
}
</style>
