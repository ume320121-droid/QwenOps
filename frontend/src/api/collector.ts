import http from './http'

export interface CollectorStatus {
  id: number
  pid: number | null
  status: 'running' | 'stopped'
  interval_seconds: number
  started_at: string | null
  last_heartbeat: string | null
  last_success_at: string | null
  last_error: string | null
}

export async function getCollectorStatus(): Promise<CollectorStatus> {
  const response = await http.get<CollectorStatus>('/collector/status')
  return response.data
}
