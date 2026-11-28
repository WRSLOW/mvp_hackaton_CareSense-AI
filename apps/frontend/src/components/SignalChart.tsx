import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { SignalPoint } from '../lib/types'

interface SignalChartProps {
  history: SignalPoint[]
  baselineMedian: number | null
}

export function SignalChart({ history, baselineMedian }: SignalChartProps) {
  const data = history.map((pt) => ({
    time: pt.timestamp.slice(11, 19),
    raw: pt.raw_rssi,
    smoothed: pt.smoothed_rssi,
  }))

  return (
    <section className="border border-[#243247] bg-[#0D1522] p-3">
      <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-xs font-semibold uppercase tracking-wider text-[#E6EDF5]">
            Real-Time RSSI Signal (dBm)
          </h2>
          <p className="text-[11px] text-[#8B9CB4]">
            Raw RSSI vs smoothed signal over rolling buffer
          </p>
        </div>
        <div className="flex items-center gap-4 text-[11px] text-[#8B9CB4]">
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 bg-[#38BDF8]" /> Raw RSSI
          </span>
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 bg-[#36D6A0]" /> Smoothed
          </span>
          {baselineMedian !== null && (
            <span className="tabular-mono text-[#F59E0B]">
              Baseline: {baselineMedian} dBm
            </span>
          )}
        </div>
      </div>

      <div className="h-56 w-full">
        {data.length === 0 ? (
          <div className="flex h-full items-center justify-center border border-dashed border-[#243247] text-xs text-[#64748B]">
            Waiting for telemetry samples...
          </div>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data} margin={{ top: 6, right: 12, left: -12, bottom: 0 }}>
              <CartesianGrid stroke="#1B283C" strokeDasharray="3 3" />
              <XAxis
                dataKey="time"
                stroke="#64748B"
                tick={{ fill: '#8B9CB4', fontSize: 10 }}
                minTickGap={24}
              />
              <YAxis
                stroke="#64748B"
                domain={['auto', 'auto']}
                tick={{ fill: '#8B9CB4', fontSize: 10 }}
                unit=" dBm"
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#111C2B',
                  borderColor: '#243247',
                  fontSize: '12px',
                  color: '#E6EDF5',
                }}
              />
              {baselineMedian !== null && (
                <ReferenceLine
                  y={baselineMedian}
                  stroke="#F59E0B"
                  strokeDasharray="4 4"
                />
              )}
              <Line
                type="monotone"
                dataKey="raw"
                stroke="#38BDF8"
                strokeWidth={1.5}
                dot={false}
                isAnimationActive={false}
              />
              <Line
                type="monotone"
                dataKey="smoothed"
                stroke="#36D6A0"
                strokeWidth={2}
                dot={false}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>
    </section>
  )
}
