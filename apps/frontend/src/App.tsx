import { useEffect, useState } from 'react'
import { DashboardHeader } from './components/DashboardHeader'
import { DeviceStatus } from './components/DeviceStatus'
import { EventHistory } from './components/EventHistory'
import { SecurityScene } from './components/SecurityScene'
import { SecurityStatus } from './components/SecurityStatus'
import { SensorMetrics } from './components/SensorMetrics'
import { SignalChart } from './components/SignalChart'
import { useTelemetry } from './hooks/useTelemetry'
import {
  acknowledgeEvent,
  armSecurity,
  disarmSecurity,
  fetchEvents,
  fetchStatus,
  resetCalibration,
  setExperimentLabel,
  startCalibration,
  startExperiment,
  startSimulation,
  stopExperiment,
  stopSimulation,
  switchSource,
} from './lib/api'
import type { DataSource, EventRecord, ExperimentLabel, SimulationScenario } from './lib/types'

export function App() {
  const { snapshot, setSnapshot, wsState, error } = useTelemetry()
  const [events, setEvents] = useState<EventRecord[]>([])
  const [busy, setBusy] = useState(false)
  const [actionError, setActionError] = useState<string | null>(null)

  const activeSource = snapshot?.source

  useEffect(() => {
    if (!activeSource) return
    fetchEvents(activeSource)
      .then(setEvents)
      .catch(() => {})
  }, [activeSource, snapshot?.security_state, snapshot?.calibration.status])

  const runAction = async (fn: () => Promise<void>) => {
    setBusy(true)
    setActionError(null)
    try {
      await fn()
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'Action failed'
      setActionError(msg)
    } finally {
      setBusy(false)
    }
  }

  if (!snapshot) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-[#080D16] p-6 text-sm text-[#8B9CB4]">
        <div className="border border-[#243247] bg-[#0D1522] px-6 py-4">
          {error ?? 'Connecting to WiGuard AI backend...'}
        </div>
      </main>
    )
  }

  return (
    <div className="min-h-screen bg-[#080D16] text-[#E6EDF5]">
      <DashboardHeader
        source={snapshot.source}
        securityState={snapshot.security_state}
        device={snapshot.device}
        wsState={wsState}
        busy={busy}
        onSwitchSource={(src: DataSource) =>
          runAction(async () => {
            setSnapshot(await switchSource(src))
          })
        }
      />

      <main className="mx-auto max-w-7xl space-y-3 p-3">
        <SecurityStatus
          source={snapshot.source}
          securityState={snapshot.security_state}
          armed={snapshot.armed}
          connected={snapshot.device.connected}
          calibration={snapshot.calibration}
          alertMessage={snapshot.alert_message}
          simulationScenario={snapshot.simulation_scenario}
          busy={busy}
          actionError={actionError ?? error}
          onStartCalibration={(quickDemo: boolean) =>
            runAction(async () => {
              await startCalibration(quickDemo)
              setSnapshot(await fetchStatus())
            })
          }
          onResetCalibration={() =>
            runAction(async () => {
              await resetCalibration()
              setSnapshot(await fetchStatus())
            })
          }
          onArm={() =>
            runAction(async () => {
              setSnapshot(await armSecurity())
            })
          }
          onDisarm={() =>
            runAction(async () => {
              setSnapshot(await disarmSecurity())
            })
          }
          onStartSimulation={(scenario: SimulationScenario) =>
            runAction(async () => {
              setSnapshot(await startSimulation(scenario))
            })
          }
          onStopSimulation={() =>
            runAction(async () => {
              setSnapshot(await stopSimulation())
            })
          }
        />

        <div className="grid gap-3 lg:grid-cols-12">
          <div className="lg:col-span-8">
            <SecurityScene
              securityState={snapshot.security_state}
              source={snapshot.source}
              motionScore={snapshot.signal.motion_score}
              anomalyScore={snapshot.signal.anomaly_score}
              currentRssi={snapshot.signal.current_rssi}
            />
          </div>
          <div className="lg:col-span-4">
            <SensorMetrics signal={snapshot.signal} calibration={snapshot.calibration} />
          </div>
        </div>

        <SignalChart
          history={snapshot.history}
          baselineMedian={snapshot.calibration.baseline_median}
        />

        <div className="grid gap-3 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <EventHistory
              events={events}
              busy={busy}
              onAcknowledge={(id: string) =>
                runAction(async () => {
                  await acknowledgeEvent(id)
                  setEvents(await fetchEvents(snapshot.source))
                })
              }
            />
          </div>
          <div className="lg:col-span-5">
            <DeviceStatus
              device={snapshot.device}
              calibration={snapshot.calibration}
              experiment={snapshot.experiment}
              busy={busy}
              onStartExperiment={() =>
                runAction(async () => {
                  await startExperiment()
                  setSnapshot(await fetchStatus())
                })
              }
              onSetLabel={(label: ExperimentLabel) =>
                runAction(async () => {
                  await setExperimentLabel(label)
                  setSnapshot(await fetchStatus())
                })
              }
              onStopExperiment={() =>
                runAction(async () => {
                  await stopExperiment()
                  setSnapshot(await fetchStatus())
                })
              }
            />
          </div>
        </div>
      </main>
    </div>
  )
}

export default App
