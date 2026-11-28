import { Activity, Cpu } from 'lucide-react'
import type { CalibrationStatus, SignalMetrics } from '../lib/types'

interface SensorMetricsProps {
  signal: SignalMetrics
  calibration: CalibrationStatus
}

function fmt(val: number | null, suffix = ''): string {
  if (val === null || Number.isNaN(val)) return '—'
  return `${val}${suffix}`
}

export function SensorMetrics({ signal, calibration }: SensorMetricsProps) {
  const cards = [
    {
      label: 'Current RSSI',
      value: fmt(signal.current_rssi, ' dBm'),
      sub:
        signal.measurement_type === 'estimated_rssi'
          ? 'Estimated from quality %'
          : signal.measurement_type === 'simulated'
            ? 'Simulated dBm'
            : signal.measurement_type === 'direct_rssi'
              ? 'Direct Windows RSSI'
              : 'No measurement',
      accent: 'text-[#38BDF8]',
    },
    {
      label: 'Signal Quality',
      value: fmt(signal.signal_quality_percent, '%'),
      sub: `Baseline med: ${fmt(calibration.baseline_median, ' dBm')}`,
      accent: 'text-[#E6EDF5]',
    },
    {
      label: 'Motion Indicator',
      value: signal.motion_score.toFixed(2),
      sub: signal.activity_detected ? 'Activity above threshold' : 'Within normal range',
      accent: signal.activity_detected ? 'text-[#F59E0B]' : 'text-[#36D6A0]',
    },
    {
      label: 'Anomaly Score',
      value: signal.anomaly_score.toFixed(2),
      sub: `Method: ${signal.detection_method}`,
      accent: signal.anomaly_score >= 0.75 ? 'text-[#EF4444]' : 'text-[#36D6A0]',
    },
    {
      label: 'Signal Variance / MAD',
      value: `${fmt(signal.variance_rssi)} / ${fmt(signal.mad)}`,
      sub: `Std: ${fmt(signal.std_rssi)} dB | Range: ${fmt(signal.trimmed_range)} dB`,
      accent: 'text-[#E6EDF5]',
    },
    {
      label: 'Model & Sampling',
      value: `${signal.effective_hz.toFixed(2)} Hz`,
      sub: signal.model_ready
        ? 'Isolation Forest + Statistical'
        : calibration.flat_baseline
          ? 'Statistical only (flat baseline)'
          : 'Statistical fallback',
      accent: 'text-[#8B9CB4]',
    },
  ]

  return (
    <aside className="flex flex-col gap-2">
      <div className="flex items-center justify-between border border-[#243247] bg-[#0D1522] px-3 py-2 text-xs">
        <span className="flex items-center gap-1.5 font-medium uppercase tracking-wider text-[#8B9CB4]">
          <Activity className="h-3.5 w-3.5 text-[#38BDF8]" />
          Telemetry Metrics
        </span>
        <span className="flex items-center gap-1 text-[11px] text-[#8B9CB4]">
          <Cpu className="h-3 w-3" />
          n={signal.sample_count}
        </span>
      </div>

      <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-1">
        {cards.map((c) => (
          <div
            key={c.label}
            className="border border-[#243247] bg-[#111C2B] px-3 py-2.5"
          >
            <div className="text-[11px] uppercase tracking-wider text-[#8B9CB4]">
              {c.label}
            </div>
            <div className={`tabular-mono mt-0.5 text-lg font-semibold ${c.accent}`}>
              {c.value}
            </div>
            <div className="mt-0.5 text-[11px] text-[#8B9CB4]">{c.sub}</div>
          </div>
        ))}
      </div>
    </aside>
  )
}
