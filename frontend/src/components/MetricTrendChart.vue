
<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import type { MetricHistory } from '@/api/history'

const props = defineProps<{
  records: MetricHistory[]
}>()

const chartContainer = ref<HTMLDivElement | null>(null)

let chart: echarts.ECharts | null = null

function updateChart() {
  if (!chart) return

  const records = [...props.records].sort(
    (a, b) =>
      new Date(a.timestamp).getTime() -
      new Date(b.timestamp).getTime(),
  )

  const times = records.map((item) =>
    new Date(item.timestamp).toLocaleTimeString(),
  )

  chart.setOption({
    tooltip: {
      trigger: 'axis',
    },
    legend: {
      data: ['CPU', '内存', '磁盘', 'Swap'],
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '8%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: times,
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%',
      },
    },
    series: [
      {
        name: 'CPU',
        type: 'line',
        smooth: true,
        data: records.map((item) => item.cpu_usage),
      },
      {
        name: '内存',
        type: 'line',
        smooth: true,
        data: records.map((item) => item.memory_usage),
      },
      {
        name: '磁盘',
        type: 'line',
        smooth: true,
        data: records.map((item) => item.disk_usage),
      },
      {
        name: 'Swap',
        type: 'line',
        smooth: true,
        data: records.map((item) => item.swap_usage),
      },
    ],
  })
}

function handleResize() {
  chart?.resize()
}

onMounted(async () => {
  await nextTick()

  if (chartContainer.value) {
    chart = echarts.init(chartContainer.value)
    updateChart()
  }

  window.addEventListener('resize', handleResize)
})

watch(
  () => props.records,
  () => {
    updateChart()
  },
  { deep: true },
)

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
  chart = null
})
</script>

<template>
  <div ref="chartContainer" class="trend-chart"></div>
</template>

<style scoped>
.trend-chart {
  width: 100%;
  height: 360px;
}

@media (max-width: 768px) {
  .trend-chart {
    height: 300px;
  }
}
</style>
