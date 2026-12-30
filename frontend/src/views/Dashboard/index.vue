
<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'

import { getCurrentMetrics, type SystemMetrics } from '@/api/metrics'
import { getMetricHistory, type MetricHistory } from '@/api/history'
import MetricTrendChart from '@/components/MetricTrendChart.vue'

import { getCollectorStatus, type CollectorStatus } from '@/api/collector'
const metrics = ref<SystemMetrics | null>(null)
const historyRecords = ref<MetricHistory[]>([])
const collectorStatus = ref<CollectorStatus | null>(null)
const collectorStatusError = ref(false)
const loading = ref(false)
const error = ref(false)

async function loadDashboardData() {
  loading.value = true
  error.value = false

  try {
    const [currentMetrics, historyResponse] = await Promise.all([
      getCurrentMetrics(),
      getMetricHistory(50),
    ])

    metrics.value = currentMetrics
    historyRecords.value = historyResponse.items
  } catch (err) {
    console.error('获取 Dashboard 数据失败：', err)
    error.value = true
    ElMessage.error('获取监控数据失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}
async function loadCollectorStatus() {
  try {
    collectorStatus.value = await getCollectorStatus()
    collectorStatusError.value = false
  } catch (err) {
    console.error('获取 Collector 状态失败：', err)
    collectorStatusError.value = true
    collectorStatus.value = null
  }
}
let refreshTimer: ReturnType<typeof setInterval> | undefined

onMounted(() => {
  loadDashboardData()
  loadCollectorStatus()

  refreshTimer = setInterval(() => {
    loadDashboardData()
    loadCollectorStatus()
  }, 5000)
})
onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})
</script>

<template>
  <div class="dashboard">
    <el-page-header title="QwenOps" content="系统监控" />

    <el-alert
      v-if="error"
      title="无法获取监控数据，请检查 FastAPI 服务"
      type="error"
      show-icon
      :closable="false"
      class="status-alert"
    />
<el-card class="collector-card">
  <template #header>
    <div class="collector-header">
      <span>后台采集器状态</span>

      <el-tag
        v-if="collectorStatus"
        :type="collectorStatus.status === 'running' ? 'success' : 'info'"
        effect="dark"
      >
        {{ collectorStatus.status === 'running' ? '运行中' : '已停止' }}
      </el-tag>

      <el-tag v-else-if="collectorStatusError" type="danger">
        状态获取失败
      </el-tag>

      <el-tag v-else type="info">
        加载中
      </el-tag>
    </div>
  </template>

  <el-row :gutter="20">
    <el-col :xs="12" :sm="6">
      <div class="collector-item">
        <div class="collector-label">进程 PID</div>
        <div class="collector-value">
          {{ collectorStatus?.pid ?? '--' }}
        </div>
      </div>
    </el-col>

    <el-col :xs="12" :sm="6">
      <div class="collector-item">
        <div class="collector-label">采集间隔</div>
        <div class="collector-value">
          {{ collectorStatus ? `${collectorStatus.interval_seconds} 秒` : '--' }}
        </div>
      </div>
    </el-col>

    <el-col :xs="12" :sm="6">
      <div class="collector-item">
        <div class="collector-label">最后成功采集</div>
        <div class="collector-value collector-time">
          {{
            collectorStatus?.last_success_at
              ? new Date(collectorStatus.last_success_at).toLocaleString()
              : '--'
          }}
        </div>
      </div>
    </el-col>

    <el-col :xs="12" :sm="6">
      <div class="collector-item">
        <div class="collector-label">最近采集错误</div>
        <div class="collector-value collector-error">
          {{ collectorStatus?.last_error ?? '无' }}
        </div>
      </div>
    </el-col>
  </el-row>

  <el-alert
    v-if="collectorStatusError"
    title="无法获取 Collector 状态，请检查后端服务"
    type="warning"
    :closable="false"
    show-icon
    class="collector-alert"
  />

  <div class="collector-note">
    状态来自数据库中的最近一次登记，不代表实时进程探测结果。
  </div>
</el-card>
    <el-row :gutter="20" class="metric-row">
      <el-col :xs="24" :sm="12" :md="12" :lg="6" :xl="6">
        <el-card class="metric-card">
          <div class="metric-title">CPU 使用率</div>
          <div class="metric-value">
            {{ metrics ? `${metrics.cpu.usage_percent}%` : '--' }}
          </div>
          <div class="metric-detail">
            {{ metrics ? `${metrics.cpu.logical_cores} 个逻辑核心` : '等待数据' }}
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12" :md="12" :lg="6" :xl="6">
        <el-card class="metric-card">
          <div class="metric-title">内存使用率</div>
          <div class="metric-value">
            {{ metrics ? `${metrics.memory.usage_percent}%` : '--' }}
          </div>
          <div class="metric-detail">
            {{ metrics ? `${metrics.memory.used_gib} / ${metrics.memory.total_gib} GiB` : '等待数据' }}
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12" :md="12" :lg="6" :xl="6">
        <el-card class="metric-card">
          <div class="metric-title">磁盘使用率</div>
          <div class="metric-value">
            {{ metrics ? `${metrics.disk.usage_percent}%` : '--' }}
          </div>
          <div class="metric-detail">
            {{ metrics ? `${metrics.disk.used_gib} / ${metrics.disk.total_gib} GiB` : '等待数据' }}
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12" :md="12" :lg="6" :xl="6">
        <el-card class="metric-card">
          <div class="metric-title">Swap 使用率</div>
          <div class="metric-value">
            {{ metrics ? `${metrics.swap.usage_percent}%` : '--' }}
          </div>
          <div class="metric-detail">
            {{ metrics ? `${metrics.swap.used_gib} / ${metrics.swap.total_gib} GiB` : '等待数据' }}
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="chart-card">
      <template #header>
        <div class="chart-header">
          <span>系统资源历史趋势</span>
          <el-tag type="success" effect="plain">
            最近 {{ historyRecords.length }} 条记录
          </el-tag>
        </div>
      </template>

      <MetricTrendChart :records="historyRecords" />
    </el-card>

    <div v-if="metrics" class="update-time">
      最近采集时间：{{ new Date(metrics.timestamp).toLocaleString() }}
    </div>
  </div>
</template>

<style scoped>
.dashboard {
  width: 100%;
  min-width: 0;
}

.status-alert {
  margin-top: 20px;
}

.collector-card {
  margin-top: 20px;
}

.collector-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.collector-item {
  padding: 8px 0;
}

.collector-label {
  color: #909399;
  font-size: 13px;
}

.collector-value {
  margin-top: 8px;
  font-size: 16px;
  font-weight: 600;
  overflow-wrap: anywhere;
}

.collector-time {
  font-size: 13px;
}

.collector-error {
  color: #f56c6c;
  font-size: 13px;
}

.collector-alert {
  margin-top: 12px;
}

.collector-note {
  margin-top: 12px;
  color: #909399;
  font-size: 12px;
}
.metric-row {
  margin-top: 24px;
}

.metric-card {
  height: 100%;
}

.metric-title {
  color: #909399;
  font-size: 14px;
}

.metric-value {
  margin-top: 12px;
  font-size: 28px;
  font-weight: 600;
}

.metric-detail {
  margin-top: 8px;
  color: #909399;
  font-size: 13px;
}

.chart-card {
  margin-top: 24px;
  width: 100%;
  box-sizing: border-box;
}

.chart-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.update-time {
  margin-top: 16px;
  color: #909399;
  font-size: 13px;
}

@media (max-width: 768px) {
  .metric-row {
    margin-top: 16px;
  }

  .metric-value {
    font-size: 24px;
  }

  .chart-card {
    margin-top: 16px;
  }
}
</style>
