
import http from './http'

export interface SystemMetrics {
  timestamp: string

  system: {
    hostname: string
    platform: string
    architecture: string
  }

  cpu: {
    logical_cores: number
    usage_percent: number
  }

  memory: {
    total_gib: number
    used_gib: number
    available_gib: number
    usage_percent: number
  }

  swap: {
    total_gib: number
    used_gib: number
    usage_percent: number
  }

  disk: {
    mount_point: string
    total_gib: number
    used_gib: number
    free_gib: number
    usage_percent: number
  }
}

export async function getCurrentMetrics(): Promise<SystemMetrics> {
  const response = await http.get<SystemMetrics>('/metrics')
  return response.data
}
