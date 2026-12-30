
<script setup lang="ts">
import { ref, watch } from 'vue'
import MetricTrendChart from '@/components/MetricTrendChart.vue'
import {
  getMetricHistory,
  type HistoryTimeRange,
  type MetricHistory,
} from '@/api/history'

const selectedRange = ref<HistoryTimeRange>('24h')
const records = ref<MetricHistory[]>([])
const totalRecords = ref(0)
const returnedRecords = ref(0)
const loading = ref(false)
const errorMessage = ref('')

const rangeOptions = [
  { label: '最近30分钟', value: '30m' },
  { label: '最近1小时', value: '1h' },
  { label: '最近6小时', value: '6h' },
  { label: '最近24小时', value: '24h' },
]

async function loadHistory() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await getMetricHistory(
      500,
      selectedRange.value,
    )

    records.value = response.items
    totalRecords.value = response.total_records
    returnedRecords.value = response.returned_records
  } catch (error) {
    records.value = []
    totalRecords.value = 0
    returnedRecords.value = 0

    errorMessage.value =
      error instanceof Error
        ? error.message
        : '历史数据加载失败，请检查后端服务'
  } finally {
    loading.value = false
  }
}

watch(selectedRange, () => {
  loadHistory()
}, { immediate: true })
</script>

<template>
  <div>
    <el-page-header title="QwenOps" content="历史趋势" />

    <el-card class="content-card">
      <template #header>
        <div class="card-header">
          <span>时间范围</span>

          <el-segmented
            v-model="selectedRange"
            :options="rangeOptions"
          />
        </div>
      </template>

      <el-row :gutter="20">
        <el-col :xs="24" :sm="12">
          <el-statistic
            title="符合条件的历史记录"
            :value="totalRecords"
          />
        </el-col>

        <el-col :xs="24" :sm="12">
          <el-statistic
            title="本次返回记录"
            :value="returnedRecords"
          />
        </el-col>
      </el-row>
    </el-card>

    <el-card class="content-card">
      <template #header>
        <div class="card-header">
          <span>系统资源历史趋势</span>
          <el-tag type="info">
            {{ selectedRange }}
          </el-tag>
        </div>
      </template>

      <div v-loading="loading" class="chart-container">
        <el-alert
          v-if="errorMessage"
          :title="errorMessage"
          type="error"
          :closable="false"
          show-icon
        />

        <el-empty
          v-else-if="!loading && records.length === 0"
          description="当前时间范围内暂无历史数据"
        />

        <MetricTrendChart
          v-else
          :records="records"
        />
      </div>
    </el-card>
  </div>
</template>

<style scoped>
.content-card {
  margin-top: 24px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}

.chart-container {
  min-height: 360px;
}

@media (max-width: 768px) {
  .card-header {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
