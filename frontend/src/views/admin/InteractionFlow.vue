<template>
  <div>
    <h2 style="font-size:22px;font-weight:700;margin:0 0 24px;">交互流程优化</h2>
    <p style="color:var(--text-secondary);margin-bottom:24px;">
      调整模型与用户的交互步骤，简化RAG检索流程，提升证明生成的连贯性
      <el-tag v-if="saving" size="small" type="warning" style="margin-left:8px;">保存中...</el-tag>
      <el-tag v-else-if="loaded" size="small" type="success" style="margin-left:8px;">已同步</el-tag>
    </p>

    <div class="flow-cards">
      <div class="flow-card glass-card">
        <h4>RAG检索参数</h4>
        <el-form label-position="top">
          <el-form-item label="检索案例数量（top_k）">
            <el-slider v-model="config.rag_top_k" :min="1" :max="10" :step="1" show-stops />
            <span class="param-desc">生成时检索的参考案例数，推荐2-3个</span>
          </el-form-item>
          <el-form-item label="模型温度（temperature）">
            <el-slider v-model="config.temperature" :min="0" :max="1" :step="0.1" />
            <span class="param-desc">较低温度生成更确定性的结果，推荐0.2-0.4</span>
          </el-form-item>
          <el-form-item label="Top-P采样">
            <el-slider v-model="config.top_p" :min="0" :max="1" :step="0.1" />
            <span class="param-desc">控制生成多样性，推荐0.7-0.9</span>
          </el-form-item>
        </el-form>
      </div>

      <div class="flow-card glass-card">
        <h4>交互流程步骤</h4>
        <el-timeline>
          <el-timeline-item timestamp="步骤1" placement="top" type="primary">
            <h5>用户输入</h5>
            <p>用户输入非形式化密码学逻辑描述</p>
          </el-timeline-item>
          <el-timeline-item timestamp="步骤2" placement="top" type="success">
            <h5>RAG检索</h5>
            <p>使用微调Embedding模型，从训练数据集和案例库检索最相关的{{ config.rag_top_k }}个参考</p>
          </el-timeline-item>
          <el-timeline-item timestamp="步骤3" placement="top" type="warning">
            <h5>提示词构造</h5>
            <p>将训练样本 + 案例库检索结果与用户输入拼接为最终提示词</p>
          </el-timeline-item>
          <el-timeline-item timestamp="步骤4" placement="top" type="primary">
            <h5>模型生成</h5>
            <p>调用DeepSeek（temperature={{ config.temperature }}, top_p={{ config.top_p }}）生成证明</p>
          </el-timeline-item>
          <el-timeline-item timestamp="步骤5" placement="top" type="danger">
            <h5>逻辑校验</h5>
            <p>RAG辅助检索常见漏洞案例，验证生成结果的逻辑完整性</p>
          </el-timeline-item>
        </el-timeline>
      </div>
    </div>

    <div class="flow-card glass-card" style="margin-top:20px;">
      <h4>RAG检索流程说明</h4>
      <div class="flow-diagram">
        <div class="flow-step"><span class="step-icon">1</span><span>输入文本</span></div>
        <div class="flow-arrow">→</div>
        <div class="flow-step active"><span class="step-icon">2</span><span>微调模型编码</span></div>
        <div class="flow-arrow">→</div>
        <div class="flow-step active"><span class="step-icon">3</span><span>数据集+案例检索</span></div>
        <div class="flow-arrow">→</div>
        <div class="flow-step active"><span class="step-icon">4</span><span>上下文拼接</span></div>
        <div class="flow-arrow">→</div>
        <div class="flow-step"><span class="step-icon">5</span><span>DeepSeek生成</span></div>
      </div>
      <p style="margin-top:16px;color:var(--text-secondary);font-size:13px;">
        本系统采用RAG增强方案：使用微调后的sentence-transformers模型进行密码学领域语义编码，
        从训练数据集样本和案例库中检索最相关的参考内容，拼接为上下文注入提示词，
        最终调用DeepSeek大模型生成证明。微调模型显著提升了密码学术语的语义匹配精度。
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const config = ref({
  rag_top_k: 3,
  temperature: 0.3,
  top_p: 0.8,
})
const saving = ref(false)
const loaded = ref(false)

async function loadConfig() {
  try {
    const res = await api.system.getConfig()
    if (res.code === 200 && res.data) {
      for (const item of res.data) {
        if (item.key in config.value) {
          config.value[item.key] = Number(item.value)
        }
      }
    }
  } catch (e) { /* 忽略 */ }
  finally { loaded.value = true }
}

async function saveKey(key) {
  if (!loaded.value) return
  saving.value = true
  try {
    await api.system.updateConfig({ key, value: String(config.value[key]) })
  } catch (e) { /* 忽略 */ }
  finally { saving.value = false }
}

let debounceTimer = null
function debounceSave(key) {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => saveKey(key), 500)
}

watch(() => config.value.rag_top_k, () => debounceSave('rag_top_k'))
watch(() => config.value.temperature, () => debounceSave('temperature'))
watch(() => config.value.top_p, () => debounceSave('top_p'))

onMounted(loadConfig)
</script>

<style lang="scss" scoped>
.flow-cards { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.flow-card { padding: 24px;
  h4 { font-size: 15px; font-weight: 600; margin: 0 0 20px; }
  h5 { font-size: 14px; font-weight: 600; margin: 0 0 4px; }
  p { font-size: 13px; color: var(--text-secondary); margin: 0; }
}
.param-desc { font-size: 12px; color: var(--text-muted); margin-top: 4px; display: block; }
.flow-diagram {
  display: flex; align-items: center; justify-content: center; gap: 8px; padding: 20px;
  .flow-step { display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 12px 16px;
    background: var(--bg-section); border-radius: 8px; border: 2px solid var(--border-color);
    &.active { border-color: var(--primary-color); background: rgba(201, 150, 59, 0.08); }
    .step-icon { width: 28px; height: 28px; border-radius: 50%; background: var(--primary-color); color: #fff;
      display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 700; }
    span:last-child { font-size: 13px; font-weight: 500; }
  }
  .flow-arrow { font-size: 20px; color: var(--text-muted); font-weight: 700; }
}
</style>
