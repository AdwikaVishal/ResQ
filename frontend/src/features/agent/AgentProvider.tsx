import { useCallback, useMemo, useState } from "react"
import { useNavigate } from "react-router-dom"
import type { AgentAction, AgentEffect, AgentActionContext } from "./agentActionTypes"
import { AgentContext } from "./agentContext"
import { handleAction } from "./AgentActionHandler"

export interface AgentProviderProps {
  children: React.ReactNode
}

export function AgentProvider({ children }: AgentProviderProps) {
  const navigate = useNavigate()
  const [status, setStatus] = useState<AgentContextValue["status"]>("idle")
  const [transcript, setTranscript] = useState<string[]>([])
  const [selectedIncident, setSelectedIncident] = useState<string | null>(null)
  const [highlightedIncident, setHighlightedIncident] = useState<string | null>(null)
  const [panelOpen, setPanelOpen] = useState(false)

  type AgentContextValue = {
    status: "idle" | "listening" | "speaking" | "error"
    transcript: string[]
    selectedIncident: string | null
    highlightedIncident: string | null
    panelOpen: boolean
    dispatchAction: (action: AgentAction) => AgentEffect[]
    setStatus: (status: AgentContextValue["status"]) => void
    addTranscript: (text: string, speaker: "user" | "agent") => void
    clearTranscript: () => void
    setPanelOpen: (open: boolean) => void
    setSelectedIncident: (id: string | null) => void
    setHighlightedIncident: (id: string | null) => void
  }

  const addTranscript = useCallback((text: string, speaker: "user" | "agent") => {
    setTranscript((prev) => [...prev, `[${speaker}] ${text}`])
  }, [])

  const clearTranscript = useCallback(() => setTranscript([]), [])

  const ctx = useMemo<AgentActionContext>(() => ({
    navigate,
    onSelectIncident: setSelectedIncident,
    onHighlightIncident: setHighlightedIncident,
    onShowResources: (params?: { lat?: number; lon?: number; radius_km?: number; query?: string }) => {
      const qp = new URLSearchParams()
      if (params?.lat !== undefined) qp.set("lat", String(params.lat))
      if (params?.lon !== undefined) qp.set("lon", String(params.lon))
      if (params?.radius_km !== undefined) qp.set("radius_km", String(params.radius_km))
      if (params?.query) qp.set("query", params.query)
      navigate(`/command/resources${qp.toString() ? `?${qp.toString()}` : ""}`)
    },
    onOpenReport: () => navigate("/citizen/report"),
    toast: (msg: string) => {
      console.log("[agent toast]", msg)
    },
  }), [navigate, setSelectedIncident, setHighlightedIncident])

  const dispatchAction = useCallback((action: AgentAction): AgentEffect[] => {
    return handleAction(action, ctx)
  }, [ctx])

  return (
    <AgentContext.Provider value={{
      status, setStatus, transcript, addTranscript, clearTranscript,
      selectedIncident, setSelectedIncident,
      highlightedIncident, setHighlightedIncident,
      panelOpen, setPanelOpen, dispatchAction,
    }}>
      {children}
    </AgentContext.Provider>
  )
}
