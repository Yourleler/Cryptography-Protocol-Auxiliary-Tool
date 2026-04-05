<template>
  <div>
    <h2 style="font-size:22px;font-weight:700;margin:0 0 24px;">模板效果评估</h2>
    <p style="color:var(--text-secondary);margin-bottom:24px;">对比不同提示词模板的生成效果，迭代优化模板内容</p>

    <div class="eval-layout">
      <!-- 模板选择 -->
      <div class="eval-panel glass-card">
        <h4>选择对比模板</h4>
        <el-form label-position="top">
          <el-form-item label="模板A">
            <el-select v-model="templateA" filterable placeholder="选择模板A" style="width:100%">
              <el-option v-for="t in templates" :key="t.id" :label="t.name" :value="t.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="模板B（留空则不使用模板）">
            <el-select v-model="templateB" filterable clearable placeholder="选择模板B（可选）" style="width:100%">
              <el-option v-for="t in templates" :key="t.id" :label="t.name" :value="t.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="测试输入">
            <el-input v-model="testInput" type="textarea" :rows="4" placeholder="输入测试用的密码学描述..." />
          </el-form-item>
          <div style="display:flex;gap:8px;">
            <el-button type="primary" :loading="comparing" @click="runComparison" :disabled="!templateA || !testInput.trim()">开始对比</el-button>
            <el-button @click="fillRandomInput" type="info" plain>随机输入</el-button>
          </div>
        </el-form>
      </div>

      <!-- 模板信息 -->
      <div class="eval-panel glass-card">
        <h4>模板使用统计</h4>
        <div v-if="templates.length > 0">
          <el-table :data="templates" size="small" stripe max-height="360">
            <el-table-column prop="name" label="模板名称" min-width="140" show-overflow-tooltip />
            <el-table-column prop="proof_type" label="证明类型" width="100">
              <template #default="{row}">
                <el-tag size="small" type="info">{{ row.proof_type === 'reduction' ? '规约' : '可组合' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="usage_count" label="使用次数" width="90" sortable />
            <el-table-column prop="created_at" label="创建时间" width="110">
              <template #default="{row}">{{ row.created_at?.slice(0, 10) }}</template>
            </el-table-column>
          </el-table>
        </div>
        <el-empty v-else description="暂无模板" />
      </div>
    </div>

    <!-- 对比结果 -->
    <div v-if="resultA || resultB || comparing" class="compare-results" style="margin-top:24px;">
      <div class="compare-col glass-card">
        <div class="compare-header">
          <h4>{{ getTemplateName(templateA) }}</h4>
          <el-tag v-if="resultA" :type="resultA.status === 'completed' ? 'success' : 'danger'" size="small">
            {{ resultA.status === 'completed' ? '生成成功' : '生成失败' }}
          </el-tag>
          <el-tag v-else-if="comparing" type="warning" size="small">生成中...</el-tag>
        </div>
        <div v-if="!resultA && comparing" class="compare-loading">
          <el-progress :percentage="progressA" :stroke-width="4" :show-text="false" color="var(--primary-color)" />
          <p>{{ hintA }}</p>
        </div>
        <pre v-else-if="resultA" class="compare-output">{{ resultA.output_text }}</pre>
      </div>
      <div class="compare-col glass-card">
        <div class="compare-header">
          <h4>{{ templateB ? getTemplateName(templateB) : '无模板（直接生成）' }}</h4>
          <el-tag v-if="resultB" :type="resultB.status === 'completed' ? 'success' : 'danger'" size="small">
            {{ resultB.status === 'completed' ? '生成成功' : '生成失败' }}
          </el-tag>
          <el-tag v-else-if="comparing" type="warning" size="small">生成中...</el-tag>
        </div>
        <div v-if="!resultB && comparing" class="compare-loading">
          <el-progress :percentage="progressB" :stroke-width="4" :show-text="false" color="var(--primary-color)" />
          <p>{{ hintB }}</p>
        </div>
        <pre v-else-if="resultB" class="compare-output">{{ resultB.output_text }}</pre>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const templates = ref([])
const templateA = ref('')
const templateB = ref('')
const testInput = ref('')
const comparing = ref(false)
const resultA = ref(null)
const resultB = ref(null)
const progressA = ref(0)
const progressB = ref(0)
const hintA = ref('')
const hintB = ref('')

let timerA = null
let timerB = null
let progTimerA = null
let progTimerB = null

const sampleInputs = [
  '证明ElGamal加密方案在DDH假设下满足IND-CPA安全性',
  '证明Schnorr签名方案在离散对数假设下满足EUF-CMA安全性',
  '在UC框架下证明OT协议的安全性',
  '证明Pedersen承诺方案的隐藏性和绑定性',
  '证明基于LWE的Regev加密方案的IND-CPA安全性',
]

const progressHints = ['提交任务...', '检索相关案例...', '模型生成中...', '模型思考中，请耐心等待...', '即将完成...']

function startProgress(side) {
  let elapsed = 0
  const update = () => {
    elapsed += 500
    let p = 0, h = progressHints[0]
    if (elapsed < 2000) { p = Math.min(15, 5 + elapsed / 200); h = progressHints[0] }
    else if (elapsed < 6000) { p = Math.min(40, 15 + (elapsed - 2000) / 200); h = progressHints[1] }
    else if (elapsed < 30000) { p = Math.min(85, 40 + (elapsed - 6000) / 600); h = elapsed < 15000 ? progressHints[2] : progressHints[3] }
    else { p = Math.min(95, 85 + (elapsed - 30000) / 3000); h = progressHints[4] }
    if (side === 'A') { progressA.value = p; hintA.value = h }
    else { progressB.value = p; hintB.value = h }
  }
  update()
  const timer = setInterval(update, 500)
  if (side === 'A') progTimerA = timer; else progTimerB = timer
}

function stopAll() {
  [timerA, timerB, progTimerA, progTimerB].forEach(t => { if (t) clearInterval(t) })
  timerA = timerB = progTimerA = progTimerB = null
}

async function loadTemplates() {
  try {
    const res = await api.prompts.getPublicList({ page: 1, page_size: 50 })
    if (res.code === 200) templates.value = res.data.list
  } catch (e) { /* 忽略 */ }
}

function getTemplateName(id) {
  const t = templates.value.find(t => t.id === id)
  return t ? t.name : `模板#${id}`
}

function fillRandomInput() {
  testInput.value = sampleInputs[Math.floor(Math.random() * sampleInputs.length)]
  ElMessage.success('已填充随机输入')
}

function pollTask(taskId, side) {
  let pollCount = 0
  const maxPolls = 90  // 最多轮询3分钟（2s * 90）
  const poll = setInterval(async () => {
    pollCount++
    try {
      const res = await api.proofs.getTaskStatus('generate', taskId)
      const done = res.code === 200 && (res.data.status === 'completed' || res.data.status === 'failed')
      const timeout = pollCount >= maxPolls
      if (done || timeout) {
        clearInterval(poll)
        const result = done ? res.data : { output_text: '生成超时，可能是API限流，请稍后重试', status: 'failed' }
        if (side === 'A') {
          if (progTimerA) { clearInterval(progTimerA); progTimerA = null }
          progressA.value = 100
          resultA.value = result
          timerA = null
        } else {
          if (progTimerB) { clearInterval(progTimerB); progTimerB = null }
          progressB.value = 100
          resultB.value = result
          timerB = null
        }
        checkDone()
      }
    } catch (e) { /* 忽略单次错误 */ }
  }, 2000)
  if (side === 'A') timerA = poll; else timerB = poll
}

function checkDone() {
  if (resultA.value && resultB.value) {
    comparing.value = false
    ElMessage.success('对比完成')
  }
}

async function runComparison() {
  if (!testInput.value.trim()) return
  stopAll()
  comparing.value = true
  resultA.value = null
  resultB.value = null
  progressA.value = 0
  progressB.value = 0

  try {
    // 串行提交避免触发API限流
    const resA = await api.proofs.generate({ input_text: testInput.value, template_id: templateA.value, use_rag: true })
    if (resA.code === 200) { startProgress('A'); pollTask(resA.data.id, 'A') }
    else { resultA.value = { output_text: resA.message || '提交失败', status: 'failed' } }

    // 延迟2秒再提交第二个，降低限流概率
    await new Promise(r => setTimeout(r, 2000))

    const resB = await api.proofs.generate({ input_text: testInput.value, template_id: templateB.value || undefined, use_rag: true })
    if (resB.code === 200) { startProgress('B'); pollTask(resB.data.id, 'B') }
    else { resultB.value = { output_text: resB.message || '提交失败', status: 'failed' } }
    checkDone()
  } catch (e) {
    ElMessage.error('对比提交失败')
    comparing.value = false
  }
}

onMounted(loadTemplates)
onUnmounted(stopAll)
</script>

<style lang="scss" scoped>
.eval-layout { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.eval-panel { padding: 24px;
  h4 { font-size: 15px; font-weight: 600; margin: 0 0 16px; }
}
.compare-results { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.compare-col { padding: 20px;
  .compare-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;
    h4 { font-size: 14px; font-weight: 600; margin: 0; }
  }
  .compare-output {
    background: var(--bg-section); padding: 16px; border-radius: var(--radius-sm); border: 1px solid var(--border-color);
    font-size: 13px; line-height: 1.7; white-space: pre-wrap; word-wrap: break-word; max-height: 400px; overflow-y: auto;
  }
  .compare-loading {
    padding: 24px 12px; text-align: center;
    p { margin-top: 10px; font-size: 13px; color: var(--text-secondary); animation: pulse 1.5s ease-in-out infinite; }
  }
}
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
</style>
