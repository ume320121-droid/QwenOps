
import http from './http'

export interface MetricHistory {
  id: number
  timestamp: string
  hostname: string
  platform: string
  architecture: string

  cpu_usage: number

  memory_total_gib: number
  memory_used_gib: number
  memory_available_gib: number
  memory_usage: number

  swap_total_gib: number
  swap_used_gib: number
  swap_usage: number

  disk_mount_point: string
  disk_total_gib: number
  disk_used_gib: number
  disk_free_gib: number
  disk_usage: number
}

export interface MetricHistoryResponse {
  total_records: number
  returned_records: number
  limit: number
  items: MetricHistory[]
}

export async function getMetricHistory(
  limit = 50,
): Promise<MetricHistoryResponse> {
  const response = await http.get<MetricHistoryResponse>(
    '/metrics/history',
    {
      params: { limit },
    },
  )

  return response.data
}
