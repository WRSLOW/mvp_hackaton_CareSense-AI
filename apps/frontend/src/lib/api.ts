import axios from 'axios'
import type {
  CalibrationStatus,
  DataSource,
  EventRecord,
  ExperimentLabel,
  ExperimentStatus,
  SimulationScenario,
  SystemStatusSnapshot,
} from './types'

const client = axios.create({
  baseURL: '/api',
  timeout: 5000,
})

export async function fetchStatus(): Promise<SystemStatusSnapshot> {
  const { data } = await client.get<SystemStatusSnapshot>('/status')
  return data
}

export async function switchSource(source: DataSource): Promise<SystemStatusSnapshot> {
  const { data } = await client.post<SystemStatusSnapshot>('/source', { source })
  return data
}

export async function startCalibration(quickDemo = false): Promise<CalibrationStatus> {
  const { data } = await client.post<CalibrationStatus>('/calibration/start', {
    quick_demo: quickDemo,
  })
  return data
}

export async function resetCalibration(): Promise<CalibrationStatus> {
  const { data } = await client.post<CalibrationStatus>('/calibration/reset')
  return data
}

export async function armSecurity(): Promise<SystemStatusSnapshot> {
  const { data } = await client.post<SystemStatusSnapshot>('/security/arm')
  return data
}

export async function disarmSecurity(): Promise<SystemStatusSnapshot> {
  const { data } = await client.post<SystemStatusSnapshot>('/security/disarm')
  return data
}

export async function fetchEvents(source?: DataSource): Promise<EventRecord[]> {
  const { data } = await client.get<EventRecord[]>('/events', {
    params: source ? { source, limit: 50 } : { limit: 50 },
  })
  return data
}

export async function acknowledgeEvent(id: string): Promise<void> {
  await client.post(`/events/${id}/ack`)
}

export async function startSimulation(
  scenario: SimulationScenario,
): Promise<SystemStatusSnapshot> {
  const { data } = await client.post<SystemStatusSnapshot>('/simulation/start', { scenario })
  return data
}

export async function stopSimulation(): Promise<SystemStatusSnapshot> {
  const { data } = await client.post<SystemStatusSnapshot>('/simulation/stop')
  return data
}

export async function startExperiment(sessionName?: string): Promise<ExperimentStatus> {
  const { data } = await client.post<ExperimentStatus>('/experiment/start', {
    session_name: sessionName ?? null,
  })
  return data
}

export async function setExperimentLabel(label: ExperimentLabel): Promise<ExperimentStatus> {
  const { data } = await client.post<ExperimentStatus>('/experiment/label', { label })
  return data
}

export async function stopExperiment(): Promise<ExperimentStatus> {
  const { data } = await client.post<ExperimentStatus>('/experiment/stop')
  return data
}

export function getExperimentExportUrl(): string {
  return '/api/experiment/export'
}
