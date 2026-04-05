<template>
  <div>
    <h2 style="font-size:22px;font-weight:700;margin:0 0 24px;">数据概览</h2>
    <div class="stat-cards">
      <div class="stat-card" v-for="s in statCards" :key="s.label">
        <div class="stat-icon" :style="{background: s.bg}"><el-icon :size="24" :style="{color: s.color}"><component :is="s.icon" /></el-icon></div>
        <div class="stat-info">
          <span class="stat-value">{{ stats[s.key] ?? '-' }}</span>
          <span class="stat-label">{{ s.label }}</span>
        </div>
      </div>
    </div>
    <div class="chart-section glass-card" style="padding:24px;margin-top:24px;">
      <h3 style="font-size:16px;font-weight:600;margin:0 0 16px;">近7日证明生成量</h3>
      <div ref="chartRef" style="height:300px;"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import api from '@/api'

const stats = ref({})
const chartRef = ref()

const adminCards = [
  { label: '注册用户', key: 'user_count', icon: 'User', bg: 'linear-gradient(135deg,#FFF3E0,#FFE0B2)', color: '#E65100' },
  { label: '开发者', key: 'developer_count', icon: 'UserFilled', bg: 'linear-gradient(135deg,#E8F5E9,#C8E6C9)', color: '#2E7D32' },
  { label: '审核通过案例', key: 'case_count', icon: 'Document', bg: 'linear-gradient(135deg,#FFF8E1,#FFECB3)', color: '#F57F17' },
  { label: '待审核案例', key: 'pending_case_count', icon: 'DocumentChecked', bg: 'linear-gradient(135deg,#FCE4EC,#F8BBD0)', color: '#C62828' },
  { label: '审核通过模板', key: 'template_count', icon: 'Files', bg: 'linear-gradient(135deg,#E0F2F1,#B2DFDB)', color: '#00695C' },
  { label: '待审核模板', key: 'pending_template_count', icon: 'Tickets', bg: 'linear-gradient(135deg,#F3E5F5,#E1BEE7)', color: '#7B1FA2' },
  { label: '证明生成总量', key: 'generation_count', icon: 'MagicStick', bg: 'linear-gradient(135deg,#E3F2FD,#BBDEFB)', color: '#1565C0' },
  { label: '校验总量', key: 'validation_count', icon: 'CircleCheck', bg: 'linear-gradient(135deg,#FBE9E7,#FFCCBC)', color: '#BF360C' },
  { label: 'RAG案例向量', key: 'rag_case_count', icon: 'Collection', bg: 'linear-gradient(135deg,#E8EAF6,#C5CAE9)', color: '#283593' },
  { label: 'RAG模板向量', key: 'rag_template_count', icon: 'DataLine', bg: 'linear-gradient(135deg,#EFEBE9,#D7CCC8)', color: '#4E342E' },
]

const devCards = [
  { label: '我的案例', key: 'my_case_total', icon: 'Document', bg: 'linear-gradient(135deg,#FFF3E0,#FFE0B2)', color: '#E65100' },
  { label: '已通过案例', key: 'my_case_approved', icon: 'DocumentChecked', bg: 'linear-gradient(135deg,#E8F5E9,#C8E6C9)', color: '#2E7D32' },
  { label: '待审核案例', key: 'my_case_pending', icon: 'DocumentCopy', bg: 'linear-gradient(135deg,#FFF8E1,#FFECB3)', color: '#F57F17' },
  { label: '草稿案例', key: 'my_case_draft', icon: 'EditPen', bg: 'linear-gradient(135deg,#FCE4EC,#F8BBD0)', color: '#C62828' },
  { label: '我的模板', key: 'my_template_total', icon: 'Files', bg: 'linear-gradient(135deg,#E0F2F1,#B2DFDB)', color: '#00695C' },
  { label: '已通过模板', key: 'my_template_approved', icon: 'Tickets', bg: 'linear-gradient(135deg,#F3E5F5,#E1BEE7)', color: '#7B1FA2' },
  { label: '待审核模板', key: 'my_template_pending', icon: 'Clock', bg: 'linear-gradient(135deg,#E3F2FD,#BBDEFB)', color: '#1565C0' },
  { label: '草稿模板', key: 'my_template_draft', icon: 'Edit', bg: 'linear-gradient(135deg,#FBE9E7,#FFCCBC)', color: '#BF360C' },
  { label: '我的生成', key: 'my_generation_count', icon: 'MagicStick', bg: 'linear-gradient(135deg,#E8EAF6,#C5CAE9)', color: '#283593' },
  { label: '我的校验', key: 'my_validation_count', icon: 'CircleCheck', bg: 'linear-gradient(135deg,#EFEBE9,#D7CCC8)', color: '#4E342E' },
]

const statCards = computed(() => stats.value.role === 'admin' ? adminCards : devCards)

onMounted(async () => {
  try {
    const res = await api.system.getDashboard()
    if (res.code === 200) {
      stats.value = res.data
      await nextTick()
      initChart(res.data.recent_generations || [])
    }
  } catch (e) { /* */ }
})

function initChart(data) {
  if (!chartRef.value) return
  const chart = echarts.init(chartRef.value)
  const dates = data.map(d => d.date).reverse()
  const counts = data.map(d => d.count).reverse()
  chart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: dates, axisLabel: { color: '#6B6560' } },
    yAxis: { type: 'value', axisLabel: { color: '#6B6560' } },
    series: [{
      data: counts, type: 'bar', itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#C9963B' }, { offset: 1, color: '#E8C373' }]), borderRadius: [6, 6, 0, 0] },
      barWidth: '40%',
    }],
    grid: { left: 50, right: 20, top: 20, bottom: 40 },
  })
  window.addEventListener('resize', () => chart.resize())
}
</script>

<style lang="scss" scoped>
.stat-cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card {
  display: flex; align-items: center; gap: 16px; padding: 20px; background: var(--bg-card);
  border: 1px solid var(--border-color); border-radius: var(--radius-md);
  .stat-icon { width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
  .stat-info { display: flex; flex-direction: column;
    .stat-value { font-size: 24px; font-weight: 700; color: var(--text-primary); }
    .stat-label { font-size: 13px; color: var(--text-muted); }
  }
}
</style>
