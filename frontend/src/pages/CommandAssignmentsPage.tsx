import { useCallback, useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { EmptyState, ErrorState } from "@/components/ui/states"
import { Spinner } from "@/components/ui/loader"
import { api } from "@/services/api"
import { useAuth } from "@/contexts/AuthContext"
import type { Assignment, Incident, Responder } from "@/types"
import { formatRelative } from "@/lib/incidents"

export function CommandAssignmentsPage() {
  const { user } = useAuth()
  const isDispatcher = user?.role === "DISPATCHER"
  const [assignments, setAssignments] = useState<Assignment[]>([])
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [responders, setResponders] = useState<Responder[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [prepareOpen, setPrepareOpen] = useState(false)
  const [prepareForm, setPrepareForm] = useState<{
    incident_id: string
    responder_id: string
    resource_id: string
  }>({ incident_id: "", responder_id: "", resource_id: "" })
  const [resources, setResources] = useState<any[]>([])
  const [preparing, setPreparing] = useState(false)
  const [prepareError, setPrepareError] = useState("")

  const load = useCallback(() => {
    setLoading(true)
    Promise.all([
      api.getAssignments(),
      api.getIncidents({ limit: 100, offset: 0 }),
      api.getResponders(),
      api.getResources({ limit: 100, offset: 0 }),
    ])
      .then(([asg, inc, resp, res]) => {
        setAssignments(asg)
        setIncidents(inc.items)
        setResponders(resp)
        setResources(res.items)
        setLoading(false)
      })
      .catch((err: any) => {
        setError(err?.message || "Unable to load assignments.")
        setLoading(false)
      })
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const handlePrepare = async (e: React.FormEvent) => {
    e.preventDefault()
    setPrepareError("")
    try {
      await api.prepareAssignment({
        incident_id: prepareForm.incident_id,
        responder_id: prepareForm.responder_id,
        resource_id: prepareForm.resource_id || undefined,
      })
      setPrepareOpen(false)
      setPrepareForm({ incident_id: "", responder_id: "", resource_id: "" })
      load()
    } catch (err: any) {
      setPrepareError(err?.message || "Failed to prepare assignment.")
    } finally {
      setPreparing(false)
    }
  }

  const handleApprove = async (id: string, approved: boolean) => {
    try {
      await api.approveAssignment(id, { approved })
      load()
    } catch (err: any) {
      setError(err?.message || "Failed to process assignment.")
    }
  }

  if (loading) return <div className="p-12"><Spinner /></div>
  if (error) return <div className="p-12"><ErrorState title="Unable to load assignments" description={error} /></div>

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-charcoal-900">Assignment review</h1>
          <p className="text-charcoal-600">Prepare and approve simulated incident assignments.</p>
        </div>
        {isDispatcher && (
          <Button variant="default" onClick={() => setPrepareOpen(true)}>
            Prepare assignment
          </Button>
        )}
      </div>

      {assignments.length === 0 ? (
        <EmptyState
          title="No assignments"
          description="There are no assignments yet."
          action={
            isDispatcher ? (
              <Button variant="outline" onClick={() => setPrepareOpen(true)}>
                Prepare an assignment
              </Button>
            ) : null
          }
        />
      ) : (
        <div className="divide-y divide-charcoal-200">
          {assignments.map((a) => {
            const inc = incidents.find((i) => i.id === a.incident_id)
            const res = responders.find((r) => r.id === a.responder_id)
            return (
              <div key={a.id} className="flex items-center justify-between p-4 hover:bg-charcoal-50 transition-colors">
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-semibold text-charcoal-900 truncate">
                    {inc?.title ?? `Incident ${a.incident_id.slice(0, 8)}`}
                  </div>
                  <div className="text-xs text-charcoal-500">
                    Responder:{" "}
                    {res?.full_name ?? res?.email ?? a.responder_id.slice(0, 8)}
                  </div>
                  <div className="text-xs text-charcoal-500">{formatRelative(a.assigned_at)}</div>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant={a.status === "approved" ? "success" : "default"}>
                    {a.status}
                  </Badge>
                  {isDispatcher && a.status === "proposed" && (
                    <div className="flex gap-1">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleApprove(a.id, true)}
                      >
                        Approve
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleApprove(a.id, false)}
                      >
                        Decline
                      </Button>
                    </div>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}

      <div className="text-xs text-charcoal-400 text-center">
        Assignments are <strong>simulated demonstration operations</strong> and do
        not represent real-world dispatches.
      </div>

      {prepareOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center" style={{ backgroundColor: "rgba(0,0,0,0.4)" }}>
          <Card className="w-full max-w-md bg-white shadow-xl">
            <CardHeader>
              <CardTitle>Prepare assignment (simulated)</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {prepareError && <div className="text-xs text-danger-600">{prepareError}</div>}
              <p className="text-xs text-charcoal-500">Select an incident, responder, and optional resource.</p>
              <Input
                label="Incident ID"
                value={prepareForm.incident_id}
                onChange={(e) => setPrepareForm({ ...prepareForm, incident_id: e.target.value })}
              />
              <Input
                label="Responder ID"
                value={prepareForm.responder_id}
                onChange={(e) => setPrepareForm({ ...prepareForm, responder_id: e.target.value })}
              />
              <Input
                label="Resource ID (optional)"
                value={prepareForm.resource_id}
                onChange={(e) => setPrepareForm({ ...prepareForm, resource_id: e.target.value })}
              />
              <div className="flex items-center gap-2 text-xs text-charcoal-500">
                Available incidents: {incidents.length} &#8226; responders: {responders.length} &#8226; resources:{" "}
                {resources.length}
              </div>
            </CardContent>
            <CardContent className="pb-0 pt-4">
              <div className="flex items-center gap-2">
                <Button variant="outline" onClick={() => setPrepareOpen(false)}>
                  Cancel
                </Button>
                <Button variant="default" onClick={handlePrepare} disabled={preparing}>
                  {preparing ? "Preparing..." : "Prepare assignment"}
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
