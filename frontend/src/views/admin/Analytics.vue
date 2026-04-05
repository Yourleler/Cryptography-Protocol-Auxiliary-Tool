<template>
  <div>
    <h2 style="font-size:22px;font-weight:700;margin:0 0 24px;">模型能力分析</h2>
    <div class="analytics-cards" v-loading="loading">
      <div class="ana-card glass-card">
        <h4>证明生成统计</h4>
        <div class="ana-stat"><span class="ana-num">{{ data.total_generations ?? '-' }}</span><span>总生成量</span></div>
        <div class="ana-stat"><span class="ana-num">{{ data.completed_generations ?? '-' }}</span><span>成功生成</span></div>
        <div class="ana-stat"><span class="ana-num" style="color:var(--secondary-color);">{{ data.generation_success_rate ?? '-' }}%</span><span>成功率</span></div>
      </div>
      <div class="ana-card glass-card">
        <h4>逻辑校验统计</h4>
        <div class="ana-stat"><span class="ana-num">{{ data.total_validations ?? '-' }}</span><span>总校验量</span></div>
        <div class="ana-stat"><span class="ana-num">{{ data.pass_validations ?? '-' }}</span><span>通过数</span></div>
        <div class="ana-stat"><span class="ana-num" style="color:var(--accent-color);">{{ data.vulnerability_detection_rate ?? '-' }}%</span><span>漏洞识别率</span></div>
      </div>
      <div class="ana-card glass-card">
        <h4>模板与RAG统计</h4>
        <div class="ana-stat"><span class="ana-num">{{ data.total_templates ?? '-' }}</span><span>可用模板数</span></div>
        <div class="ana-stat"><span class="ana-num">{{ data.issue_validations ?? '-' }}</span><span>发现问题数</span></div>
      </div>
    </div>

    <div class="chart-area glass-card" style="padding:24px;margin-top:24px;">
      <h3 style="font-size:16px;font-weight:600;margin:0 0 16px;">生成效果对比</h3>
      <div ref="pieRef" style="height:320px;"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import api from '@/api'

const loading = ref(false)
const data = ref({})
const pieRef = ref()

onMounted(async () => {
  loading.value = true
  try {
    const analyticsRes = await api.proofs.getAnalytics()
    if (analyticsRes.code === 200) {
      data.value = analyticsRes.data
      await nextTick()
      initChart()
    }
  } catch (e) { /* 忽略 */ }
  finally { loading.value = false }
})

function initChart() {
  if (!pieRef.value) return
  const chart = echarts.init(pieRef.value)
  chart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie', radius: ['40%', '70%'], center: ['50%', '45%'],
      itemStyle: { borderRadius: 8, borderColor: '#fff', borderWidth: 2 },
      label: { show: true, fontSize: 13 },
      data: [
        { value: data.value.completed_generations || 0, name: '成功生成', itemStyle: { color: '#2BAF7C' } },
        { value: (data.value.total_generations || 0) - (data.value.completed_generations || 0), name: '生成失败', itemStyle: { color: '#E07B5A' } },
        { value: data.value.pass_validations || 0, name: '校验通过', itemStyle: { color: '#C9963B' } },
        { value: data.value.issue_validations || 0, name: '发现问题', itemStyle: { color: '#E8C373' } },
      ]
    }]
  })
  window.addEventListener('resize', () => chart.resize())
}
</script>

<style lang="scss" scoped>
.analytics-cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
.ana-card { padding: 24px;
  h4 { font-size: 15px; font-weight: 600; margin: 0 0 20px; color: var(--text-primary); }
  .ana-stat { display: flex; align-items: baseline; gap: 8px; margin-bottom: 12px;
    .ana-num { font-size: 28px; font-weight: 700; color: var(--primary-color); }
    span:last-child { font-size: 13px; color: var(--text-muted); }
  }
}
</style>
