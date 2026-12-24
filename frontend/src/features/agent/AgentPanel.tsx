import { useAgent } from "@/features/agent/agentContext"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { AgentStatus } from "@/features/agent/AgentStatus"
import { AgentTranscript } from "@/features/agent/AgentTranscript"

export function AgentPanel() {
  const { panelOpen, setPanelOpen, setStatus, dispatchAction } = useAgent()
  if (!panelOpen) return null

  const sendDemoAction = (type: any) => {
    const action = {
      type,
      payload: {},
      ts: new Date().toISOString(),
      request_id: crypto.randomUUID(),
    }
    setStatus("listening")
    setTimeout(() => {
      dispatchAction(action)
      setStatus("idle")
    }, 600)
  }

  return (
    <Card className="fixed bottom-20 right-6 z-50 w-[420px] shadow-operational bg-white">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-base">Voice agent (Voqalize)</CardTitle>
          <Button variant="ghost" size="sm" onClick={() => setPanelOpen(false)}>&#10006;</Button>
        </div>
        <div className="flex items-center gap-2 mt-2">
          <span className="text-xs font-medium text-charcoal-500">Status</span>
          <AgentStatus />
        </div>
      </CardHeader>
      <CardContent className="p-4 space-y-3">
        <AgentTranscript />
        <div className="grid grid-cols-3 gap-2">
          <Button variant="outline" size="sm" onClick={() => sendDemoAction("OpenIncidentReport")}>
            Report
          </Button>
          <Button variant="outline" size="sm" onClick={() => sendDemoAction("ShowIncidentOnMap")}>
            Map
          </Button>
          <Button variant="outline" size="sm" onClick={() => sendDemoAction("OpenAssignmentReview")}>
            Assignments
          </Button>
        </div>
        <p className="text-xs text-charcoal-400">
          Surface for the Voqalize client adapter. Real voice integration is implemented by Member 3.
        </p>
      </CardContent>
    </Card>
  )
}
