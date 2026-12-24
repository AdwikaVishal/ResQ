import { useAgent } from "@/features/agent/agentContext"

export function AgentStatus() {
  const { status } = useAgent()
  const label: Record<string, string> = {
    idle: "Idle",
    listening: "Listening",
    speaking: "Speaking",
    error: "Error",
  }
  const color: Record<string, string> = {
    idle: "bg-charcoal-200 text-charcoal-700",
    listening: "bg-resq-50 text-resq-900 border border-resq-200",
    speaking: "bg-teal-50 text-teal-900 border border-teal-200",
    error: "bg-danger-50 text-danger-900 border border-danger-200",
  }
  return (
    <span className={`inline-flex items-center gap-2 rounded-full border px-2.5 py-0.5 text-xs font-semibold ${color[status] ?? color.idle}`}>
      <span
        className={`w-1.5 h-1.5 rounded-full ${status === "listening" || status === "speaking" ? "animate-pulse bg-current" : "bg-current opacity-40"}`}
      />
      {label[status] ?? status}
    </span>
  )
}
