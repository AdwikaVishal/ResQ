import { useAgent } from "@/features/agent/agentContext"

export function AgentTranscript() {
  const { transcript, clearTranscript } = useAgent()
  return (
    <div className="max-h-[200px] overflow-y-auto border border-charcoal-200 rounded-lg p-3 text-xs text-charcoal-600 font-mono bg-charcoal-50">
      {transcript.length === 0 ? (
        <p className="text-charcoal-400 italic">No transcript yet.</p>
      ) : (
        transcript.map((line, i) => (
          <div key={i} className="mb-1 truncate">{line}</div>
        ))
      )}
      <button
        onClick={clearTranscript}
        className="mt-2 text-xs text-resq-600 underline underline-offset-4 hover:text-resq-500"
      >
        Clear transcript
      </button>
    </div>
  )
}
