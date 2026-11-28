import { useEffect, useRef, useState } from 'react'
import { fetchStatus } from '../lib/api'
import type { SystemStatusSnapshot } from '../lib/types'

export type WsConnectionState = 'connecting' | 'connected' | 'disconnected'

export function useTelemetry() {
  const [snapshot, setSnapshot] = useState<SystemStatusSnapshot | null>(null)
  const [wsState, setWsState] = useState<WsConnectionState>('connecting')
  const [error, setError] = useState<string | null>(null)
  const retryRef = useRef<number | null>(null)

  useEffect(() => {
    let active = true
    let socket: WebSocket | null = null

    const connect = () => {
      if (!active) return
      setWsState('connecting')
      const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
      const wsUrl = `${proto}//${window.location.host}/ws/telemetry`
      socket = new WebSocket(wsUrl)

      socket.onopen = () => {
        if (!active) return
        setWsState('connected')
        setError(null)
      }

      socket.onmessage = (ev: MessageEvent<string>) => {
        if (!active) return
        try {
          const data = JSON.parse(ev.data) as SystemStatusSnapshot
          setSnapshot(data)
        } catch {
          setError('Invalid telemetry payload')
        }
      }

      socket.onerror = () => {
        if (!active) return
        setError('WebSocket connection error')
      }

      socket.onclose = () => {
        if (!active) return
        setWsState('disconnected')
        retryRef.current = window.setTimeout(connect, 1500)
      }
    }

    fetchStatus()
      .then((initial) => {
        if (active) setSnapshot(initial)
      })
      .catch(() => {
        if (active) setError('Backend unreachable on /api/status')
      })

    connect()

    return () => {
      active = false
      if (retryRef.current !== null) {
        window.clearTimeout(retryRef.current)
      }
      if (socket && socket.readyState <= WebSocket.OPEN) {
        socket.close()
      }
    }
  }, [])

  return { snapshot, setSnapshot, wsState, error }
}
