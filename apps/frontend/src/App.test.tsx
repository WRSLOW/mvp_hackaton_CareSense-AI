import '@testing-library/jest-dom/vitest'
import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { DashboardHeader } from './components/DashboardHeader'
import { EventHistory } from './components/EventHistory'
import { SecurityScene } from './components/SecurityScene'
import { SecurityStatus } from './components/SecurityStatus'
import type { CalibrationStatus, DeviceStatus, EventRecord } from './lib/types'

const baseDevice: DeviceStatus = {
  device_id: 'laptop-wifi-001',
  source: 'SIMULATION',
  connected: true,
  interface: 'sim0',
  radio_link_id: 'sim-link-001',
  acquisition_method: 'deterministic_simulator',
  last_seen: '2026-11-28T06:00:00Z',
  effective_hz: 4.0,
  valid_samples: 50,
  failed_polls: 0,
  repeated_values: 0,
  last_error: null,
}

const baseCal: CalibrationStatus = {
  status: 'ready',
  valid: true,
  quick_demo: false,
  source: 'SIMULATION',
  radio_link_id: 'sim-link-001',
  progress_percent: 100,
  elapsed_sec: 60,
  min_duration_sec: 60,
  max_duration_sec: 120,
  valid_samples: 100,
  min_samples: 100,
  baseline_mean: -58.0,
  baseline_median: -58.0,
  baseline_std: 0.25,
  baseline_mad: 0.15,
  baseline_range: 1.0,
  flat_baseline: false,
  message: 'Calibration ready',
  completed_at: '2026-11-28T06:01:00Z',
}

describe('WiGuard AI Dashboard Components', () => {
  it('renders permanent SIMULATION label and offline device status', () => {
    render(
      <DashboardHeader
        source="SIMULATION"
        securityState="OFFLINE"
        device={{ ...baseDevice, connected: false }}
        wsState="connected"
        onSwitchSource={vi.fn()}
        busy={false}
      />,
    )
    expect(screen.getByTestId('source-badge')).toHaveTextContent('SIMULATION (SYNTHETIC)')
    expect(screen.getByText('Sensor Offline')).toBeInTheDocument()
  })

  it('renders security alert banner and Away Mode controls', () => {
    render(
      <SecurityStatus
        source="SIMULATION"
        securityState="ALERT"
        armed={true}
        connected={true}
        calibration={baseCal}
        alertMessage="Indikasi aktivitas tidak wajar terdeteksi."
        simulationScenario="sustained_level_shift"
        busy={false}
        actionError={null}
        onStartCalibration={vi.fn()}
        onResetCalibration={vi.fn()}
        onArm={vi.fn()}
        onDisarm={vi.fn()}
        onStartSimulation={vi.fn()}
        onStopSimulation={vi.fn()}
      />,
    )
    expect(screen.getByRole('alert')).toHaveTextContent('Indikasi aktivitas tidak wajar terdeteksi.')
    expect(screen.getByText('Disarm Security')).toBeInTheDocument()
  })

  it('renders 2D observatory fallback when WebGL is unavailable', () => {
    render(
      <SecurityScene
        securityState="ARMED_NORMAL"
        source="LAPTOP_LIVE"
        motionScore={0.12}
        anomalyScore={0.18}
        currentRssi={-64}
      />,
    )
    expect(screen.getByLabelText('2D RF Field Observatory')).toBeInTheDocument()
  })

  it('renders event history and acknowledge action', () => {
    const events: EventRecord[] = [
      {
        id: 'ev-1',
        timestamp: '2026-11-28T06:05:00Z',
        event_type: 'security_alert',
        severity: 'critical',
        description: 'Anomali sinyal terdeteksi',
        device_id: 'sim-wifi-001',
        data_source: 'SIMULATION',
        radio_link_id: 'sim-link-001',
        motion_score: 0.85,
        anomaly_score: 0.91,
        detection_method: 'hybrid',
        acknowledged: false,
      },
    ]
    const onAck = vi.fn()
    render(<EventHistory events={events} onAcknowledge={onAck} busy={false} />)
    expect(screen.getByText('Anomali sinyal terdeteksi')).toBeInTheDocument()
    screen.getByText('Acknowledge').click()
    expect(onAck).toHaveBeenCalledWith('ev-1')
  })
})
