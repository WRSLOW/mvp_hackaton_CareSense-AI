import { Radio, ShieldAlert, Wifi, WifiOff } from 'lucide-react'
import type { WsConnectionState } from '../hooks/useTelemetry'
import type { DataSource, DeviceStatus, SecurityState } from '../lib/types'

interface DashboardHeaderProps {
  source: DataSource
  securityState: SecurityState
  device: DeviceStatus
  wsState: WsConnectionState
  onSwitchSource: (source: DataSource) => void
  busy: boolean
}

export function DashboardHeader({
  source,
  securityState,
  device,
  wsState,
  onSwitchSource,
  busy,
}: DashboardHeaderProps) {
  const isSim = source === 'SIMULATION'

  return (
    <header className="flex flex-wrap items-center justify-between gap-3 border-b border-[#243247] bg-[#0D1522] px-4 py-3">
      <div className="flex items-center gap-3">
        <div className="flex h-9 w-9 items-center justify-center border border-[#36D6A0]/40 bg-[#111C2B] text-[#36D6A0]">
          <Radio className="h-5 w-5" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-base font-semibold tracking-tight text-[#E6EDF5]">
              WiGuard AI
            </h1>
            <span className="border border-[#243247] bg-[#111C2B] px-2 py-0.5 text-[11px] uppercase tracking-wider text-[#8B9CB4]">
              Security Observatory
            </span>
          </div>
          <p className="text-xs text-[#8B9CB4]">
            Beyond the Camera. Beyond the Blind Spot.
          </p>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <span
          data-testid="source-badge"
          className={`inline-flex items-center gap-1.5 border px-2.5 py-1 text-xs font-semibold tracking-wide ${
            isSim
              ? 'border-[#F59E0B]/50 bg-[#F59E0B]/10 text-[#F59E0B]'
              : 'border-[#36D6A0]/50 bg-[#36D6A0]/10 text-[#36D6A0]'
          }`}
        >
          {isSim ? 'SIMULATION (SYNTHETIC)' : 'LAPTOP LIVE'}
        </span>

        <div className="flex items-center border border-[#243247] bg-[#080D16] p-0.5 text-xs">
          <button
            type="button"
            disabled={busy}
            onClick={() => onSwitchSource('LAPTOP_LIVE')}
            className={`px-2.5 py-1 transition-colors ${
              source === 'LAPTOP_LIVE'
                ? 'bg-[#111C2B] font-medium text-[#36D6A0]'
                : 'text-[#8B9CB4] hover:text-[#E6EDF5]'
            }`}
          >
            Laptop Live
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={() => onSwitchSource('SIMULATION')}
            className={`px-2.5 py-1 transition-colors ${
              source === 'SIMULATION'
                ? 'bg-[#111C2B] font-medium text-[#F59E0B]'
                : 'text-[#8B9CB4] hover:text-[#E6EDF5]'
            }`}
          >
            Simulation
          </button>
          <button
            type="button"
            disabled
            title="Arduino UNO Q hardware integration deferred to M7"
            className="cursor-not-allowed px-2.5 py-1 text-[#64748B]"
          >
            Arduino (Pending HW)
          </button>
        </div>

        <div className="flex items-center gap-1.5 border border-[#243247] bg-[#111C2B] px-2.5 py-1 text-xs">
          {device.connected ? (
            <Wifi className="h-3.5 w-3.5 text-[#36D6A0]" />
          ) : (
            <WifiOff className="h-3.5 w-3.5 text-[#EF4444]" />
          )}
          <span className={device.connected ? 'text-[#E6EDF5]' : 'text-[#EF4444]'}>
            {device.connected ? 'Sensor Connected' : 'Sensor Offline'}
          </span>
        </div>

        <div className="flex items-center gap-1.5 border border-[#243247] bg-[#111C2B] px-2.5 py-1 text-xs text-[#8B9CB4]">
          <ShieldAlert className="h-3.5 w-3.5 text-[#38BDF8]" />
          <span>WS: {wsState}</span>
          <span className="text-[#243247]">|</span>
          <span className="tabular-mono text-[#E6EDF5]">{securityState}</span>
        </div>
      </div>
    </header>
  )
}
