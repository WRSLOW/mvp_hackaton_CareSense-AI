export type DataSource = 'SIMULATION' | 'LAPTOP_LIVE' | 'ARDUINO_LIVE'
export type MeasurementType = 'direct_rssi' | 'estimated_rssi' | 'simulated'
export type SecurityState =
  | 'OFFLINE'
  | 'CALIBRATING'
  | 'READY'
  | 'DISARMED'
  | 'ARMED_NORMAL'
  | 'ACTIVITY_DETECTED'
  | 'ALERT'
export type DetectionMethod = 'statistical' | 'isolation_forest' | 'hybrid' | 'unavailable'
export type SimulationScenario =
  | 'stable'
  | 'noise'
  | 'short_disturbance'
  | 'sustained_level_shift'
  | 'sustained_variance'
  | 'disconnected'
  | 'reconnected'
export type ExperimentLabel =
  | 'unlabeled'
  | 'still_baseline'
  | 'human_movement'
  | 'visual_obstruction'

export interface SignalPoint {
  timestamp: string
  raw_rssi: number
  smoothed_rssi: number
  baseline_median: number | null
  activity_detected: boolean
  alert_active: boolean
}

export interface SignalMetrics {
  current_rssi: number | null
  smoothed_rssi: number | null
  measurement_type: MeasurementType | null
  signal_quality_percent: number | null
  mean_rssi: number | null
  median_rssi: number | null
  std_rssi: number | null
  variance_rssi: number | null
  signal_range: number | null
  trimmed_range: number | null
  mean_abs_diff: number | null
  mad: number | null
  baseline_deviation: number | null
  motion_score: number
  anomaly_score: number
  activity_detected: boolean
  detection_method: DetectionMethod
  model_ready: boolean
  sample_count: number
  effective_hz: number
}

export interface CalibrationStatus {
  status: 'idle' | 'calibrating' | 'ready' | 'failed'
  valid: boolean
  quick_demo: boolean
  source: DataSource | null
  radio_link_id: string | null
  progress_percent: number
  elapsed_sec: number
  min_duration_sec: number
  max_duration_sec: number
  valid_samples: number
  min_samples: number
  baseline_mean: number | null
  baseline_median: number | null
  baseline_std: number | null
  baseline_mad: number | null
  baseline_range: number | null
  flat_baseline: boolean
  message: string
  completed_at: string | null
}

export interface DeviceStatus {
  device_id: string | null
  source: DataSource
  connected: boolean
  interface: string | null
  radio_link_id: string | null
  acquisition_method: string
  last_seen: string | null
  effective_hz: number
  valid_samples: number
  failed_polls: number
  repeated_values: number
  last_error: string | null
}

export interface EventRecord {
  id: string
  timestamp: string
  event_type: string
  severity: 'info' | 'warning' | 'critical'
  description: string
  device_id: string
  data_source: DataSource
  radio_link_id: string | null
  motion_score: number | null
  anomaly_score: number | null
  detection_method: string
  acknowledged: boolean
}

export interface ExperimentStatus {
  active: boolean
  session_id: string | null
  current_label: ExperimentLabel
  recorded_rows: number
}

export interface SystemStatusSnapshot {
  type: 'telemetry'
  timestamp: string
  source: DataSource
  simulation_scenario: SimulationScenario | null
  security_state: SecurityState
  armed: boolean
  led_pattern: string
  alert_message: string | null
  device: DeviceStatus
  calibration: CalibrationStatus
  signal: SignalMetrics
  experiment: ExperimentStatus
  history: SignalPoint[]
}
