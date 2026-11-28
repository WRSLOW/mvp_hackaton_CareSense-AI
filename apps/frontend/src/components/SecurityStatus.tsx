import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Lock,
  LockOpen,
  RotateCcw,
  Shield,
  ShieldOff,
  SlidersHorizontal,
} from 'lucide-react'
import type {
  CalibrationStatus,
  DataSource,
  SecurityState,
  SimulationScenario,
} from '../lib/types'

interface SecurityStatusProps {
  source: DataSource
  securityState: SecurityState
  armed: boolean
  connected: boolean
  calibration: CalibrationStatus
  alertMessage: string | null
  simulationScenario: SimulationScenario | null
  busy: boolean
  actionError: string | null
  onStartCalibration: (quickDemo: boolean) => void
  onResetCalibration: () => void
  onArm: () => void
  onDisarm: () => void
  onStartSimulation: (scenario: SimulationScenario) => void
  onStopSimulation: () => void
}

const STATE_BADGE: Record<SecurityState, { label: string; color: string }> = {
  OFFLINE: { label: 'OFFLINE / MONITORING UNAVAILABLE', color: 'border-[#64748B] text-[#94A3B8] bg-[#64748B]/10' },
  CALIBRATING: { label: 'CALIBRATING BASELINE', color: 'border-[#38BDF8] text-[#38BDF8] bg-[#38BDF8]/10' },
  READY: { label: 'READY TO ARM', color: 'border-[#36D6A0] text-[#36D6A0] bg-[#36D6A0]/10' },
  DISARMED: { label: 'DISARMED (MONITORING ONLY)', color: 'border-[#243247] text-[#E6EDF5] bg-[#111C2B]' },
  ARMED_NORMAL: { label: 'AWAY MODE ARMED — NORMAL', color: 'border-[#36D6A0] text-[#36D6A0] bg-[#36D6A0]/15' },
  ACTIVITY_DETECTED: { label: 'SIGNAL ACTIVITY DETECTED', color: 'border-[#F59E0B] text-[#F59E0B] bg-[#F59E0B]/15' },
  ALERT: { label: 'SECURITY ALERT', color: 'border-[#EF4444] text-[#EF4444] bg-[#EF4444]/20' },
}

const SCENARIOS: { value: SimulationScenario; label: string }[] = [
  { value: 'stable', label: 'Stable Signal' },
  { value: 'noise', label: 'Normal Noise' },
  { value: 'short_disturbance', label: 'Short Disturbance' },
  { value: 'sustained_level_shift', label: 'Sustained Level Shift' },
  { value: 'sustained_variance', label: 'Sustained Variance' },
  { value: 'disconnected', label: 'Device Disconnected' },
  { value: 'reconnected', label: 'Device Reconnected' },
]

export function SecurityStatus({
  source,
  securityState,
  armed,
  connected,
  calibration,
  alertMessage,
  simulationScenario,
  busy,
  actionError,
  onStartCalibration,
  onResetCalibration,
  onArm,
  onDisarm,
  onStartSimulation,
  onStopSimulation,
}: SecurityStatusProps) {
  const badge = STATE_BADGE[securityState]
  const canArm = connected && calibration.valid && !armed && !busy

  return (
    <section className="space-y-3 border border-[#243247] bg-[#0D1522] p-3">
      {securityState === 'ALERT' && alertMessage && (
        <div
          role="alert"
          className="flex flex-wrap items-center justify-between gap-3 border border-[#EF4444] bg-[#EF4444]/15 px-3 py-2 text-sm text-[#FCA5A5]"
        >
          <div className="flex items-center gap-2 font-medium">
            <AlertTriangle className="h-4 w-4 shrink-0 text-[#EF4444]" />
            <span>{alertMessage}</span>
          </div>
          <span className="border border-[#EF4444]/40 px-2 py-0.5 text-xs text-[#E6EDF5]">
            CCTV Verification Recommended (External App)
          </span>
        </div>
      )}

      {actionError && (
        <div className="border border-[#F59E0B]/50 bg-[#F59E0B]/10 px-3 py-1.5 text-xs text-[#FCD34D]">
          {actionError}
        </div>
      )}

      <div className="grid gap-3 lg:grid-cols-12">
        <div className="flex flex-wrap items-center justify-between gap-3 border border-[#243247] bg-[#111C2B] p-3 lg:col-span-5">
          <div className="space-y-1">
            <div className="text-[11px] uppercase tracking-wider text-[#8B9CB4]">
              Security State & Away Mode
            </div>
            <div className={`inline-flex items-center gap-2 border px-2.5 py-1 text-xs font-semibold ${badge.color}`}>
              {securityState === 'ALERT' ? (
                <AlertTriangle className="h-3.5 w-3.5" />
              ) : securityState === 'ACTIVITY_DETECTED' ? (
                <Activity className="h-3.5 w-3.5" />
              ) : armed ? (
                <Lock className="h-3.5 w-3.5" />
              ) : calibration.valid ? (
                <CheckCircle2 className="h-3.5 w-3.5" />
              ) : (
                <LockOpen className="h-3.5 w-3.5" />
              )}
              <span>{badge.label}</span>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {!armed ? (
              <button
                type="button"
                disabled={!canArm}
                onClick={onArm}
                className="inline-flex items-center gap-1.5 border border-[#36D6A0]/60 bg-[#36D6A0]/15 px-3 py-1.5 text-xs font-semibold text-[#36D6A0] transition-colors hover:bg-[#36D6A0]/25 disabled:cursor-not-allowed disabled:border-[#243247] disabled:bg-transparent disabled:text-[#64748B]"
              >
                <Shield className="h-3.5 w-3.5" />
                Activate Away Mode
              </button>
            ) : (
              <button
                type="button"
                disabled={busy}
                onClick={onDisarm}
                className="inline-flex items-center gap-1.5 border border-[#F59E0B]/60 bg-[#F59E0B]/15 px-3 py-1.5 text-xs font-semibold text-[#F59E0B] transition-colors hover:bg-[#F59E0B]/25"
              >
                <ShieldOff className="h-3.5 w-3.5" />
                Disarm Security
              </button>
            )}
          </div>
        </div>

        <div className="space-y-2 border border-[#243247] bg-[#111C2B] p-3 lg:col-span-4">
          <div className="flex items-center justify-between text-xs">
            <span className="flex items-center gap-1.5 uppercase tracking-wider text-[#8B9CB4]">
              <SlidersHorizontal className="h-3.5 w-3.5 text-[#38BDF8]" />
              Calibration ({calibration.source ?? source})
            </span>
            <span className="tabular-mono text-[#E6EDF5]">
              {calibration.valid_samples}/{calibration.min_samples} samples ({calibration.progress_percent}%)
            </span>
          </div>

          <div className="h-1.5 w-full overflow-hidden bg-[#080D16]">
            <div
              className={`h-full transition-all duration-300 ${
                calibration.status === 'failed'
                  ? 'bg-[#EF4444]'
                  : calibration.valid
                    ? 'bg-[#36D6A0]'
                    : 'bg-[#38BDF8]'
              }`}
              style={{ width: `${Math.min(100, calibration.progress_percent)}%` }}
            />
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="text-[11px] text-[#8B9CB4]">{calibration.message}</span>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                disabled={!connected || busy || calibration.status === 'calibrating'}
                onClick={() => onStartCalibration(false)}
                className="border border-[#38BDF8]/50 bg-[#38BDF8]/10 px-2.5 py-1 text-xs font-medium text-[#38BDF8] hover:bg-[#38BDF8]/20 disabled:cursor-not-allowed disabled:border-[#243247] disabled:bg-transparent disabled:text-[#64748B]"
              >
                Calibrate (60s)
              </button>
              <button
                type="button"
                disabled={!connected || busy || calibration.status === 'calibrating'}
                onClick={() => onStartCalibration(true)}
                title="Experimental quick calibration (15s / 20 samples)"
                className="border border-[#243247] px-2 py-1 text-xs text-[#8B9CB4] hover:text-[#E6EDF5] disabled:cursor-not-allowed disabled:text-[#64748B]"
              >
                Quick (15s)
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={onResetCalibration}
                aria-label="Reset Calibration"
                className="border border-[#243247] p-1 text-[#8B9CB4] hover:text-[#E6EDF5]"
              >
                <RotateCcw className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
        </div>

        <div className="space-y-2 border border-[#243247] bg-[#111C2B] p-3 lg:col-span-3">
          <div className="text-[11px] uppercase tracking-wider text-[#8B9CB4]">
            Simulation Controls
          </div>
          <div className="flex flex-wrap items-center gap-1.5">
            <select
              aria-label="Simulation Scenario"
              value={simulationScenario ?? 'stable'}
              onChange={(e) => onStartSimulation(e.target.value as SimulationScenario)}
              className="flex-1 border border-[#243247] bg-[#080D16] px-2 py-1 text-xs text-[#E6EDF5]"
            >
              {SCENARIOS.map((sc) => (
                <option key={sc.value} value={sc.value}>
                  {sc.label}
                </option>
              ))}
            </select>
            <button
              type="button"
              disabled={busy}
              onClick={() => onStartSimulation(simulationScenario ?? 'stable')}
              className="border border-[#F59E0B]/50 bg-[#F59E0B]/10 px-2.5 py-1 text-xs font-medium text-[#F59E0B] hover:bg-[#F59E0B]/20"
            >
              Run
            </button>
            {source === 'SIMULATION' && (
              <button
                type="button"
                disabled={busy}
                onClick={onStopSimulation}
                className="border border-[#243247] px-2 py-1 text-xs text-[#8B9CB4] hover:text-[#E6EDF5]"
              >
                Stop
              </button>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
