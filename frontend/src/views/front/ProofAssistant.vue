<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="section-title">证明辅助生成</h1>
      <p class="section-subtitle">上传非形式化的密码学逻辑描述，获取模型输出的证明步骤</p>
    </div>
    <div class="assistant-layout">
      <div class="input-panel glass-card">
        <div class="panel-header">
          <h3>输入区域</h3>
          <el-select v-model="selectedTemplate" placeholder="选择提示词模板(可选)" clearable style="width:240px;" @change="onTemplateSelect">
            <el-option v-for="t in templates" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </div>
        <el-input v-model="inputText" type="textarea" :rows="10" placeholder="请输入密码学方案/协议的非形式化描述..." />
        <div class="action-row">
          <el-button type="primary" :loading="generating" @click="handleGenerate" :disabled="!inputText.trim()">
            <el-icon><MagicStick /></el-icon> 生成证明
          </el-button>
          <el-button :loading="validating" @click="handleValidate" :disabled="!outputText.trim()">
            <el-icon><CircleCheck /></el-icon> 逻辑校验
          </el-button>
          <el-button @click="fillRandomExample" type="info" plain>
            <el-icon><Refresh /></el-icon> 随机示例
          </el-button>
          <el-switch v-model="useRag" active-text="RAG增强" inactive-text="" style="margin-left:auto;" />
        </div>
      </div>
      <div class="output-panel glass-card">
        <div class="panel-header">
          <h3>输出区域</h3>
          <el-tag v-if="status" :type="status === 'completed' ? 'success' : status === 'failed' ? 'danger' : 'warning'" size="small">
            {{ status === 'completed' ? '生成完成' : status === 'failed' ? '生成失败' : '生成中...' }}
          </el-tag>
        </div>
        <!-- 任务执行中进度动画 -->
        <div class="task-progress" v-if="status === 'processing'">
          <div class="progress-steps">
            <div class="step" :class="{ active: taskStep >= 1, done: taskStep > 1 }">
              <div class="step-dot"></div><span>提交任务</span>
            </div>
            <div class="step-line" :class="{ active: taskStep >= 2 }"></div>
            <div class="step" :class="{ active: taskStep >= 2, done: taskStep > 2 }">
              <div class="step-dot"></div><span>RAG检索</span>
            </div>
            <div class="step-line" :class="{ active: taskStep >= 3 }"></div>
            <div class="step" :class="{ active: taskStep >= 3 }">
              <div class="step-dot"></div><span>模型生成</span>
            </div>
          </div>
          <el-progress :percentage="taskProgress" :stroke-width="6" :show-text="false" color="var(--primary-color)" style="margin-top:20px;" />
          <p class="progress-hint">{{ taskHint }}</p>
        </div>
        <div class="output-content" v-else-if="outputText">
          <pre>{{ outputText }}</pre>
        </div>
        <div class="output-empty" v-else>
          <div class="empty-icon">
            <el-icon :size="48" color="var(--text-muted)"><Document /></el-icon>
          </div>
          <p>证明结果将在此处显示</p>
        </div>
      </div>
    </div>
    <div class="rag-refs glass-card" v-if="ragRefs.length > 0">
      <h3>RAG参考案例</h3>
      <div class="ref-list">
        <div class="ref-item" v-for="r in ragRefs" :key="r.id">
          <router-link :to="`/cases/${r.id}`" class="ref-title">{{ r.title }}</router-link>
          <el-tag size="small" type="info" style="margin-left:8px;">相似度 {{ (r.score * 100).toFixed(1) }}%</el-tag>
        </div>
      </div>
    </div>
    <div class="validation-result glass-card" v-if="validationResult">
      <h3>逻辑校验结果</h3>
      <el-tag :type="validationResult.result === 'pass' ? 'success' : 'warning'" style="margin-bottom:12px;">
        {{ validationResult.result === 'pass' ? '逻辑通过' : '发现问题' }}
      </el-tag>
      <pre>{{ validationResult.issues_found }}</pre>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import api from '@/api'

const userStore = useUserStore()
const inputText = ref('')
const outputText = ref('')
const status = ref('')
const selectedTemplate = ref('')
const templates = ref([])
const generating = ref(false)
const validating = ref(false)
const validationResult = ref(null)
const generationId = ref(null)
const useRag = ref(true)
const ragRefs = ref([])

// 任务进度状态
const taskStep = ref(0)
const taskProgress = ref(0)
const taskHint = ref('')
let pollTimer = null
let progressTimer = null

const hints = [
  '正在提交任务...',
  '正在检索相关案例...',
  '正在调用大语言模型生成证明...',
  '模型正在思考中，请耐心等待...',
  '即将完成，正在整理输出结果...',
]

function startProgressAnimation() {
  taskStep.value = 1
  taskProgress.value = 5
  taskHint.value = hints[0]
  let elapsed = 0
  progressTimer = setInterval(() => {
    elapsed += 500
    if (elapsed < 2000) {
      taskStep.value = 1
      taskProgress.value = Math.min(15, 5 + elapsed / 200)
      taskHint.value = hints[0]
    } else if (elapsed < 6000) {
      taskStep.value = 2
      taskProgress.value = Math.min(40, 15 + (elapsed - 2000) / 200)
      taskHint.value = hints[1]
    } else if (elapsed < 30000) {
      taskStep.value = 3
      taskProgress.value = Math.min(85, 40 + (elapsed - 6000) / 600)
      taskHint.value = elapsed < 15000 ? hints[2] : hints[3]
    } else {
      taskProgress.value = Math.min(95, 85 + (elapsed - 30000) / 3000)
      taskHint.value = hints[4]
    }
  }, 500)
}

function stopProgressAnimation() {
  if (progressTimer) { clearInterval(progressTimer); progressTimer = null }
}

function stopPolling() {
  if (pollTimer) { clearInterval(pollTimer); pollTimer = null }
  stopProgressAnimation()
}

const sampleInputs = [
  '请证明ElGamal加密方案在DDH假设下满足IND-CPA安全性。\n\n方案描述：\n- 密钥生成：选择素数阶群G，生成元g，随机选择x，计算h=g^x，公钥pk=(G,g,h)，私钥sk=x\n- 加密：对消息m∈G，随机选择r，计算c1=g^r, c2=m·h^r\n- 解密：计算m=c2/c1^x\n\n请给出完整的规约证明，将IND-CPA攻击者规约到DDH判定问题。',
  '请证明Schnorr签名方案在离散对数假设下，在随机预言机模型中满足EUF-CMA安全性。\n\n方案描述：\n- 密钥生成：选择素数阶群G，生成元g，随机选择x，计算y=g^x\n- 签名：随机选择k，计算r=g^k，e=H(m||r)，s=k-xe mod q\n- 验证：计算r\'=g^s·y^e，检查e=H(m||r\')\n\n使用Forking Lemma给出安全性证明。',
  '请证明在UC（通用可组合）框架下，基于理想功能F_OT构造的1-out-of-2不经意传输协议的安全性。\n\n协议描述：\n- 发送方持有输入(m0, m1)\n- 接收方持有选择位b\n- 协议结束后接收方获得m_b，发送方不知道b\n\n请构造模拟器S，证明真实世界与理想世界的不可区分性。',
  '请证明Pedersen承诺方案满足计算隐藏性和完美绑定性（在离散对数假设下）。\n\n方案描述：\n- 公共参数：素数阶群G，生成元g,h（其中log_g(h)未知）\n- 承诺：对消息m，随机选择r，计算C=g^m·h^r\n- 打开：公开(m,r)，验证C=g^m·h^r\n\n分别证明隐藏性和绑定性。',
  '请证明基于LWE（Learning With Errors）假设的Regev公钥加密方案满足IND-CPA安全性。\n\n方案描述：\n- 参数：n维格，模数q，误差分布χ\n- 密钥生成：随机选择矩阵A，秘密向量s，误差e，公钥(A, b=As+e)\n- 加密：选择随机向量r，计算密文(c1=A^T·r, c2=b^T·r+⌊q/2⌋·m)\n\n将语义安全性规约到LWE判定问题。',
  '请证明Diffie-Hellman密钥交换协议在CDH假设下的安全性，并分析其在中间人攻击下的脆弱性。\n\n协议描述：\n- Alice选择随机数a，发送A=g^a\n- Bob选择随机数b，发送B=g^b\n- 共享密钥K=g^{ab}\n\n证明被动攻击者无法计算共享密钥，并讨论主动攻击场景。',
  '请分析RSA-OAEP填充方案在随机预言机模型下的IND-CCA2安全性证明。\n\n说明：\n- RSA函数：f(x)=x^e mod N\n- OAEP填充使用两个哈希函数G和H\n- 加密：对消息m，选择随机r，计算s=m⊕G(r), t=r⊕H(s)，密文c=f(s||t)\n\n给出从CCA2攻击者到RSA单向性的规约。',
  '请证明基于配对的BLS签名方案在CDH假设下（在随机预言机模型中）满足EUF-CMA安全性。\n\n方案描述：\n- 密钥生成：随机选择x，公钥pk=g^x（g为G2的生成元）\n- 签名：σ=H(m)^x（H映射到G1）\n- 验证：检查e(σ,g)=e(H(m),pk)\n\n利用配对性质构造规约证明。'
]

function fillRandomExample() {
  const idx = Math.floor(Math.random() * sampleInputs.length)
  inputText.value = sampleInputs[idx]
  outputText.value = ''
  status.value = ''
  validationResult.value = null
  ElMessage.success('已填充随机示例')
}

async function loadTemplates() {
  try {
    const res = await api.prompts.getPublicList({ page: 1, page_size: 50 })
    if (res.code === 200) templates.value = res.data.list
  } catch (e) { /* 忽略 */ }
}

function onTemplateSelect(id) {
  if (id) {
    const tpl = templates.value.find(t => t.id === id)
    if (tpl) ElMessage.info(`已选择模板: ${tpl.name}`)
  }
}

async function handleGenerate() {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    return
  }
  stopPolling()
  generating.value = true
  status.value = 'processing'
  outputText.value = ''
  validationResult.value = null
  ragRefs.value = []

  try {
    const res = await api.proofs.generate({
      input_text: inputText.value,
      template_id: selectedTemplate.value || undefined,
      use_rag: useRag.value
    })
    if (res.code === 200) {
      generationId.value = res.data.id
      startProgressAnimation()
      pollTimer = setInterval(() => pollGenerateStatus(res.data.id), 2000)
    } else {
      status.value = 'failed'
      outputText.value = res.message || '提交失败'
      generating.value = false
    }
  } catch (e) {
    status.value = 'failed'
    outputText.value = '提交失败，请稍后重试'
    generating.value = false
  }
}

async function pollGenerateStatus(taskId) {
  try {
    const res = await api.proofs.getTaskStatus('generate', taskId)
    if (res.code === 200) {
      const data = res.data
      if (data.status === 'completed') {
        stopPolling()
        taskProgress.value = 100
        taskHint.value = '生成完成！'
        setTimeout(() => {
          outputText.value = data.output_text
          status.value = 'completed'
          ragRefs.value = data.rag_refs || []
          generating.value = false
        }, 400)
      } else if (data.status === 'failed') {
        stopPolling()
        outputText.value = data.output_text || '生成失败'
        status.value = 'failed'
        generating.value = false
      }
    }
  } catch (e) { /* 忽略单次轮询错误 */ }
}

async function handleValidate() {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    return
  }
  validating.value = true
  validationResult.value = null

  try {
    const res = await api.proofs.validate({
      input_proof: outputText.value,
      generation_id: generationId.value
    })
    if (res.code === 200) {
      const valId = res.data.id
      const valPoll = setInterval(async () => {
        try {
          const sr = await api.proofs.getTaskStatus('validate', valId)
          if (sr.code === 200) {
            const d = sr.data
            if (d.result !== 'pass' || d.issues_found) {
              clearInterval(valPoll)
              validationResult.value = d
              validating.value = false
              ElMessage.success('校验完成')
            }
          }
        } catch (e) { /* 忽略 */ }
      }, 2000)
      // 超时保护 120s
      setTimeout(() => {
        clearInterval(valPoll)
        if (validating.value) {
          validating.value = false
          ElMessage.warning('校验超时')
        }
      }, 120000)
    }
  } catch (e) {
    validating.value = false
    ElMessage.error('校验提交失败')
  }
}

onMounted(loadTemplates)
onUnmounted(stopPolling)
</script>

<style lang="scss" scoped>
.assistant-layout { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-bottom: 24px; }
.input-panel, .output-panel { padding: 24px; }
.panel-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;
  h3 { font-size: 16px; font-weight: 600; margin: 0; } }
.action-row { display: flex; gap: 12px; margin-top: 16px; }
.output-content pre {
  background: var(--bg-section); padding: 20px; border-radius: var(--radius-sm); border: 1px solid var(--border-color);
  font-size: 14px; line-height: 1.8; white-space: pre-wrap; word-wrap: break-word; max-height: 400px; overflow-y: auto;
}
.output-empty { text-align: center; padding: 60px 20px; color: var(--text-muted);
  p { margin-top: 12px; font-size: 14px; } }
.action-row { align-items: center; }
.rag-refs { padding: 20px; margin-bottom: 16px;
  h3 { font-size: 15px; font-weight: 600; margin: 0 0 12px; }
  .ref-list { display: flex; flex-direction: column; gap: 8px; }
  .ref-item { display: flex; align-items: center; }
  .ref-title { color: var(--primary-color); text-decoration: none; font-size: 14px; &:hover { text-decoration: underline; } }
}
.task-progress {
  padding: 30px 20px;
  .progress-steps {
    display: flex; align-items: center; justify-content: center; gap: 0;
    .step {
      display: flex; flex-direction: column; align-items: center; gap: 6px;
      .step-dot {
        width: 24px; height: 24px; border-radius: 50%; border: 2px solid var(--border-color);
        background: var(--bg-section); transition: all 0.3s;
      }
      span { font-size: 12px; color: var(--text-muted); transition: all 0.3s; }
      &.active .step-dot { border-color: var(--primary-color); background: rgba(201, 150, 59, 0.15); }
      &.active span { color: var(--primary-color); font-weight: 600; }
      &.done .step-dot { background: var(--primary-color); border-color: var(--primary-color); }
    }
    .step-line {
      width: 60px; height: 2px; background: var(--border-color); margin: 0 8px; margin-bottom: 22px; transition: all 0.3s;
      &.active { background: var(--primary-color); }
    }
  }
  .progress-hint { text-align: center; margin-top: 12px; font-size: 13px; color: var(--text-secondary); animation: pulse 1.5s ease-in-out infinite; }
}
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
.validation-result { padding: 24px; margin-top: 24px;
  h3 { font-size: 16px; font-weight: 600; margin: 0 0 12px; }
  pre { background: var(--bg-section); padding: 16px; border-radius: var(--radius-sm); font-size: 14px; line-height: 1.8; white-space: pre-wrap; }
}
</style>
