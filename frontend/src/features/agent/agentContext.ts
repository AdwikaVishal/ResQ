import { createContext, useContext } from "react"
import type { AgentAction, AgentEffect } from "./agentActionTypes"

export interface AgentContextValue {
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

const AgentContext = createContext<AgentContextValue | undefined>(undefined)

export function useAgent() {
  const ctx = useContext(AgentContext)
  if (!ctx) throw new Error("useAgent must be used within an AgentProvider")
  return ctx
}

export { AgentContext }
