import { OrbitControls } from '@react-three/drei'
import { Canvas, useFrame } from '@react-three/fiber'
import { Component, type ReactNode, useMemo, useRef, useState } from 'react'
import * as THREE from 'three'
import type { DataSource, SecurityState } from '../lib/types'

interface SecuritySceneProps {
  securityState: SecurityState
  source: DataSource
  motionScore: number
  anomalyScore: number
  currentRssi: number | null
}

const STATE_HEX: Record<SecurityState, string> = {
  OFFLINE: '#64748B',
  CALIBRATING: '#38BDF8',
  READY: '#36D6A0',
  DISARMED: '#8B9CB4',
  ARMED_NORMAL: '#36D6A0',
  ACTIVITY_DETECTED: '#F59E0B',
  ALERT: '#EF4444',
}

function isWebGLSupported(): boolean {
  try {
    const canvas = document.createElement('canvas')
    return Boolean(
      window.WebGLRenderingContext &&
        (canvas.getContext('webgl') || canvas.getContext('experimental-webgl')),
    )
  } catch {
    return false
  }
}

class WebGLErrorBoundary extends Component<
  { fallback: ReactNode; children: ReactNode },
  { hasError: boolean }
> {
  state = { hasError: false }

  static getDerivedStateFromError(): { hasError: boolean } {
    return { hasError: true }
  }

  render() {
    if (this.state.hasError) return this.props.fallback
    return this.props.children
  }
}

function RfPulseRings({ color, intensity }: { color: string; intensity: number }) {
  const ring1 = useRef<THREE.Mesh>(null)
  const ring2 = useRef<THREE.Mesh>(null)

  useFrame(({ clock }) => {
    const t = clock.getElapsedTime() * (1.2 + intensity * 2.5)
    if (ring1.current) {
      const s = 0.6 + ((t % 2.0) / 2.0) * 2.2
      ring1.current.scale.set(s, s, 1)
    }
    if (ring2.current) {
      const s = 0.6 + (((t + 1.0) % 2.0) / 2.0) * 2.2
      ring2.current.scale.set(s, s, 1)
    }
  })

  return (
    <group position={[0, 0.05, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      <mesh ref={ring1}>
        <ringGeometry args={[0.95, 1.02, 48]} />
        <meshBasicMaterial color={color} transparent opacity={0.55} side={THREE.DoubleSide} />
      </mesh>
      <mesh ref={ring2}>
        <ringGeometry args={[0.95, 1.02, 48]} />
        <meshBasicMaterial color={color} transparent opacity={0.35} side={THREE.DoubleSide} />
      </mesh>
    </group>
  )
}

function Observatory3D({
  color,
  intensity,
}: {
  color: string
  intensity: number
}) {
  return (
    <Canvas camera={{ position: [5.5, 4.2, 5.5], fov: 45 }} dpr={[1, 1.5]}>
      <color attach="background" args={['#080D16']} />
      <ambientLight intensity={0.6} />
      <gridHelper args={[10, 20, '#243247', '#132033']} position={[0, 0, 0]} />

      {/* Wireframe Room Boundary */}
      <mesh position={[0, 1.25, 0]}>
        <boxGeometry args={[6, 2.5, 4]} />
        <meshBasicMaterial color="#243247" wireframe />
      </mesh>

      {/* AP Transmitter Node */}
      <mesh position={[-2.2, 0.9, 0]}>
        <boxGeometry args={[0.25, 0.5, 0.25]} />
        <meshBasicMaterial color="#38BDF8" />
      </mesh>

      {/* Receiver Node (Laptop / UNO Q) */}
      <mesh position={[2.2, 0.6, 0]}>
        <boxGeometry args={[0.3, 0.25, 0.3]} />
        <meshBasicMaterial color={color} />
      </mesh>

      {/* Illustrative Fresnel Link Envelope */}
      <mesh position={[0, 0.75, 0]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.55, 0.55, 4.4, 24, 1, true]} />
        <meshBasicMaterial color={color} wireframe transparent opacity={0.22 + intensity * 0.35} />
      </mesh>

      <RfPulseRings color={color} intensity={intensity} />
      <OrbitControls enablePan={false} maxPolarAngle={Math.PI / 2.1} minDistance={4} maxDistance={11} />
    </Canvas>
  )
}

function Observatory2D({
  securityState,
  color,
  motionScore,
  currentRssi,
}: {
  securityState: SecurityState
  color: string
  motionScore: number
  currentRssi: number | null
}) {
  const pulseRadius = 34 + Math.round(motionScore * 34)
  return (
    <div className="relative flex h-full w-full flex-col items-center justify-center bg-[#080D16] p-4">
      <svg viewBox="0 0 520 220" className="h-full max-h-64 w-full" aria-label="2D RF Field Observatory">
        <defs>
          <pattern id="grid2d" width="26" height="26" patternUnits="userSpaceOnUse">
            <path d="M 26 0 L 0 0 0 26" fill="none" stroke="#132033" strokeWidth="1" />
          </pattern>
        </defs>
        <rect x="10" y="10" width="500" height="200" fill="url(#grid2d)" stroke="#243247" strokeWidth="1.5" />

        {/* Illustrative Fresnel Link Ellipse */}
        <ellipse
          cx="260"
          cy="110"
          rx="165"
          ry="52"
          fill={color}
          fillOpacity={0.07 + motionScore * 0.14}
          stroke={color}
          strokeOpacity="0.45"
          strokeDasharray="6 4"
        />

        {/* Direct Link Line */}
        <line x1="95" y1="110" x2="425" y2="110" stroke="#38BDF8" strokeWidth="1.5" strokeDasharray="4 3" />

        {/* Pulse Ring */}
        <circle
          cx="260"
          cy="110"
          r={pulseRadius}
          fill="none"
          stroke={color}
          strokeWidth="1.5"
          strokeOpacity="0.7"
        />

        {/* Transmitter (AP) */}
        <rect x="83" y="98" width="24" height="24" fill="#111C2B" stroke="#38BDF8" strokeWidth="1.5" />
        <text x="95" y="142" textAnchor="middle" fill="#8B9CB4" fontSize="10">
          WiFi AP
        </text>

        {/* Receiver (Laptop / Sensor) */}
        <rect x="413" y="98" width="24" height="24" fill="#111C2B" stroke={color} strokeWidth="1.5" />
        <text x="425" y="142" textAnchor="middle" fill="#8B9CB4" fontSize="10">
          Receiver
        </text>

        <text x="260" y="34" textAnchor="middle" fill={color} fontSize="12" fontWeight="600">
          {securityState} {currentRssi !== null ? `(${currentRssi} dBm)` : ''}
        </text>
      </svg>
    </div>
  )
}

export function SecurityScene({
  securityState,
  source,
  motionScore,
  anomalyScore,
  currentRssi,
}: SecuritySceneProps) {
  const webglAvailable = useMemo(() => isWebGLSupported(), [])
  const [mode, setMode] = useState<'2d' | '3d'>(webglAvailable ? '3d' : '2d')
  const color = STATE_HEX[securityState]
  const intensity = Math.max(motionScore, anomalyScore)

  const fallback2d = (
    <Observatory2D
      securityState={securityState}
      color={color}
      motionScore={motionScore}
      currentRssi={currentRssi}
    />
  )

  return (
    <section className="flex flex-col border border-[#243247] bg-[#0D1522]">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#243247] px-3 py-2">
        <div>
          <h2 className="text-xs font-semibold uppercase tracking-wider text-[#E6EDF5]">
            Security Observatory ({mode.toUpperCase()})
          </h2>
          <p className="text-[11px] text-[#8B9CB4]">
            Illustrative RF link visualization — single RSSI link does not track spatial coordinates
          </p>
        </div>

        <div className="flex items-center gap-1 border border-[#243247] bg-[#080D16] p-0.5 text-xs">
          <button
            type="button"
            onClick={() => setMode('2d')}
            className={`px-2 py-0.5 ${mode === '2d' ? 'bg-[#111C2B] text-[#36D6A0]' : 'text-[#8B9CB4]'}`}
          >
            2D View
          </button>
          <button
            type="button"
            disabled={!webglAvailable}
            onClick={() => setMode('3d')}
            className={`px-2 py-0.5 ${
              mode === '3d' ? 'bg-[#111C2B] text-[#36D6A0]' : 'text-[#8B9CB4]'
            } disabled:cursor-not-allowed disabled:text-[#64748B]`}
          >
            3D View
          </button>
        </div>
      </div>

      <div className="relative h-72 w-full">
        {mode === '3d' && webglAvailable ? (
          <WebGLErrorBoundary fallback={fallback2d}>
            <Observatory3D color={color} intensity={intensity} />
          </WebGLErrorBoundary>
        ) : (
          fallback2d
        )}

        <div className="pointer-events-none absolute bottom-2 left-2 border border-[#243247] bg-[#080D16]/90 px-2 py-1 text-[10px] text-[#8B9CB4]">
          Source: {source} | Motion: {motionScore.toFixed(2)} | Anomaly: {anomalyScore.toFixed(2)}
        </div>
      </div>
    </section>
  )
}
