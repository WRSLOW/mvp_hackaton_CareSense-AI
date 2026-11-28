import { Download, FlaskConical } from 'lucide-react'
import { getExperimentExportUrl } from '../lib/api'
import type {
  CalibrationStatus,
  DeviceStatus as DeviceStatusType,
  ExperimentLabel,
  ExperimentStatus,
} from '../lib/types'

interface DeviceStatusProps {
  device: DeviceStatusType
  calibration: CalibrationStatus
  experiment: ExperimentStatus
  busy: boolean
  onStartExperiment: () => void
  onSetLabel: (label: ExperimentLabel) => void
  onStopExperiment: () => void
}

const LABELS: { value: ExperimentLabel; label: string }[] = [
  { value: 'still_baseline', label: 'Mark Still / Baseline' },
  { value: 'human_movement', label: 'Mark Human Movement' },
  { value: 'visual_obstruction', label: 'Mark Visual Obstruction' },
  { value: 'unlabeled', label: 'Mark Unlabeled' },
]

export function DeviceStatus({
  device,
  calibration,
  experiment,
  busy,
  onStartExperiment,
  onSetLabel,
  onStopExperiment,
}: DeviceStatusProps) {
  return (
    <section className="space-y-3 border border-[#243247] bg-[#0D1522] p-3">
      <div>
        <h2 className="mb-2 text-xs font-semibold uppercase tracking-wider text-[#E6EDF5]">
          Device Health & Acquisition
        </h2>
        <dl className="grid grid-cols-2 gap-x-3 gap-y-1.5 text-xs">
          <dt className="text-[#8B9CB4]">Device ID</dt>
          <dd className="tabular-mono text-right text-[#E6EDF5]">{device.device_id ?? '—'}</dd>

          <dt className="text-[#8B9CB4]">Interface / Link</dt>
          <dd className="tabular-mono text-right text-[#E6EDF5]">
            {device.interface ?? '—'} ({device.radio_link_id ?? '—'})
          </dd>

          <dt className="text-[#8B9CB4]">Acquisition</dt>
          <dd className="tabular-mono text-right text-[#E6EDF5]">{device.acquisition_method}</dd>

          <dt className="text-[#8B9CB4]">Sampling Rate</dt>
          <dd className="tabular-mono text-right text-[#38BDF8]">{device.effective_hz.toFixed(2)} Hz</dd>

          <dt className="text-[#8B9CB4]">Valid / Failed / Repeat</dt>
          <dd className="tabular-mono text-right text-[#E6EDF5]">
            {device.valid_samples} / {device.failed_polls} / {device.repeated_values}
          </dd>

          <dt className="text-[#8B9CB4]">Calibration Ready</dt>
          <dd className="tabular-mono text-right text-[#E6EDF5]">
            {calibration.valid ? 'Yes' : 'No'}
          </dd>
        </dl>
        {device.last_error && (
          <p className="mt-2 border border-[#EF4444]/40 bg-[#EF4444]/10 px-2 py-1 text-[11px] text-[#FCA5A5]">
            {device.last_error}
          </p>
        )}
      </div>

      <div className="border-t border-[#243247] pt-3">
        <div className="mb-2 flex items-center justify-between text-xs">
          <span className="flex items-center gap-1.5 font-semibold uppercase tracking-wider text-[#E6EDF5]">
            <FlaskConical className="h-3.5 w-3.5 text-[#36D6A0]" />
            Human Motion Experiment
          </span>
          <span className="tabular-mono text-[11px] text-[#8B9CB4]">
            {experiment.active ? `Active (${experiment.recorded_rows} rows)` : 'Idle'}
          </span>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {!experiment.active ? (
            <button
              type="button"
              disabled={busy}
              onClick={onStartExperiment}
              className="border border-[#36D6A0]/50 bg-[#36D6A0]/10 px-2.5 py-1 text-xs text-[#36D6A0] hover:bg-[#36D6A0]/20"
            >
              Start Experiment
            </button>
          ) : (
            <>
              {LABELS.map((item) => (
                <button
                  key={item.value}
                  type="button"
                  disabled={busy}
                  onClick={() => onSetLabel(item.value)}
                  className={`border px-2 py-1 text-[11px] ${
                    experiment.current_label === item.value
                      ? 'border-[#38BDF8] bg-[#38BDF8]/15 text-[#38BDF8]'
                      : 'border-[#243247] text-[#8B9CB4] hover:text-[#E6EDF5]'
                  }`}
                >
                  {item.label}
                </button>
              ))}
              <button
                type="button"
                disabled={busy}
                onClick={onStopExperiment}
                className="border border-[#EF4444]/50 bg-[#EF4444]/10 px-2.5 py-1 text-xs text-[#EF4444]"
              >
                Stop & Save CSV
              </button>
            </>
          )}

          {experiment.recorded_rows > 0 && (
            <a
              href={getExperimentExportUrl()}
              download="wiguard_experiment.csv"
              className="inline-flex items-center gap-1 border border-[#243247] px-2.5 py-1 text-xs text-[#E6EDF5] hover:border-[#38BDF8]"
            >
              <Download className="h-3 w-3" /> Export CSV
            </a>
          )}
        </div>
      </div>
    </section>
  )
}
