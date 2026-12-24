import { useAgent } from "@/features/agent/agentContext"
import { Button } from "@/components/ui/button"

export function AgentLauncher() {
  const { panelOpen, setPanelOpen, setStatus } = useAgent() as any
  return (
    <Button
      variant="destructive"
      size="icon"
      className="fixed bottom-6 right-6 z-50 shadow-operational"
      onClick={() => {
        setPanelOpen(!panelOpen)
        setStatus("idle")
      }}
      aria-label="Open voice agent"
    >
      &#128231;
    </Button>
  )
}
