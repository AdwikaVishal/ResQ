import { useCallback, useEffect, useRef, useState } from "react"
import { useAgent } from "@/features/agent/agentContext"
import { api } from "@/services/api"
import {
  initVoqalizeClient,
  startVoqalizeSession,
  endVoqalizeSession,
  isVoqalizeConnected,
} from "@/services/voqalize-client"
import type { AgentAction } from "@/features/agent/agentActionTypes"
import { isAgentAction } from "@/features/agent/agentActionTypes"

interface UseVoqalizeConnectionProps {
  language?: string
  autoStart?: boolean
}

export function useVoqalizeConnection({ language = "en", autoStart = false }: UseVoqalizeConnectionProps = {}) {
  const { user, token, isAuthenticated, dispatchAction } = useAgent() as any
  const [connected, setConnected] = useState(false)
  const [connecting, setConnecting] = useState(false)
  const started = useRef(false)

  const handleUICommand = useCallback((command: string, payload: unknown) => {
    if (!isAgentAction({ type: command as any, payload, ts: "", request_id: "" })) {
      console.warn("Unsupported Voqalize action:", command)
      return
    }
    const action = {
      type: command as any,
      payload,
      ts: new Date().toISOString(),
      request_id: crypto.randomUUID(),
    } as AgentAction
    dispatchAction(action)
  }, [dispatchAction])

  useEffect(() => {
    if (!started.current && isAuthenticated && user && token) {
      started.current = true
      initVoqalizeClient(handleUICommand)
    }
  }, [isAuthenticated, user, token, handleUICommand])

  const startSession = useCallback(async () => {
    if (!user || !isAuthenticated) return
    setConnecting(true)
    try {
      const params = await api.post<{
        webrtc_request_params: { endpoint: string; headers: Record<string, string> }
        session_id: string
      }>("/voice/session/connect", { language })
      await startVoqalizeSession(params)
      setConnected(true)
    } catch (err) {
      console.error("Failed to start Voqalize session:", err)
    } finally {
      setConnecting(false)
    }
  }, [user, isAuthenticated, language])

  const stopSession = useCallback(async () => {
    await endVoqalizeSession()
    setConnected(false)
    started.current = false
  }, [])

  useEffect(() => {
    if (connected && !isVoqalizeConnected()) {
      setConnected(false)
    }
  }, [connected])

  return {
    connected,
    connecting,
    startSession,
    stopSession,
    isConnected: isVoqalizeConnected(),
    autoStart,
  }
}
