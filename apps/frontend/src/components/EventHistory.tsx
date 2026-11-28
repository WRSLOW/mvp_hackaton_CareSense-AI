import { CheckCircle2 } from 'lucide-react'
import type { EventRecord } from '../lib/types'

interface EventHistoryProps {
  events: EventRecord[]
  onAcknowledge: (id: string) => void
  busy: boolean
}

const SEV_STYLE: Record<EventRecord['severity'], string> = {
  info: 'border-[#38BDF8]/40 text-[#38BDF8]',
  warning: 'border-[#F59E0B]/50 text-[#F59E0B]',
  critical: 'border-[#EF4444]/60 text-[#EF4444]',
}

export function EventHistory({ events, onAcknowledge, busy }: EventHistoryProps) {
  return (
    <section className="flex flex-col border border-[#243247] bg-[#0D1522] p-3">
      <div className="mb-2 flex items-center justify-between">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-[#E6EDF5]">
          Security Event History
        </h2>
        <span className="tabular-mono text-[11px] text-[#8B9CB4]">
          {events.length} events
        </span>
      </div>

      {events.length === 0 ? (
        <div className="flex h-40 items-center justify-center border border-dashed border-[#243247] text-xs text-[#64748B]">
          No security events recorded yet for this source.
        </div>
      ) : (
        <div className="max-h-60 space-y-1.5 overflow-y-auto pr-1">
          {events.map((ev) => (
            <div
              key={ev.id}
              className="flex flex-wrap items-center justify-between gap-2 border border-[#243247] bg-[#111C2B] px-2.5 py-2 text-xs"
            >
              <div className="space-y-0.5">
                <div className="flex flex-wrap items-center gap-2">
                  <span className={`border px-1.5 py-0.5 text-[10px] uppercase ${SEV_STYLE[ev.severity]}`}>
                    {ev.severity}
                  </span>
                  <span className="border border-[#243247] px-1.5 py-0.5 text-[10px] text-[#8B9CB4]">
                    {ev.data_source}
                  </span>
                  <span className="tabular-mono text-[11px] text-[#8B9CB4]">
                    {ev.timestamp.slice(11, 19)} UTC
                  </span>
                </div>
                <p className="text-[#E6EDF5]">{ev.description}</p>
              </div>

              {ev.acknowledged ? (
                <span className="inline-flex items-center gap-1 text-[11px] text-[#36D6A0]">
                  <CheckCircle2 className="h-3.5 w-3.5" /> Ack
                </span>
              ) : (
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => onAcknowledge(ev.id)}
                  className="border border-[#243247] px-2 py-1 text-[11px] text-[#E6EDF5] hover:border-[#36D6A0] hover:text-[#36D6A0]"
                >
                  Acknowledge
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </section>
  )
}
