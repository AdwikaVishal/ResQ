import { useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { EmptyState, ErrorState } from "@/components/ui/states"
import { Spinner } from "@/components/ui/loader"
import { api } from "@/services/api"
import { useAuth } from "@/contexts/AuthContext"
import type { Assignment, Incident } from "@/types"
import { formatRelative, severityColor, statusColor } from "@/lib/incidents"

export function ResponderDashboardPage() {
  const { user } = useAuth()
  const [assignments, setAssignments] = useState<Assignment[]>([])
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    setLoading(true)
    Promise.all([api.getAssignments(), api.getIncidents({ limit: 100, offset: 0 })])
      .then(([asg, inc]) => {
        const mine = asg.filter((a) => a.responder_id === user?.id)
        const ids = [...new Set(mine.map((a) => a.incident_id))]
        setIncidents(inc.items.filter((i) => ids.includes(i.id)))
        setAssignments(mine)
        setLoading(false)
      })
      .catch((err: any) => { setError(err?.message || "Unable to load dashboard."); setLoading(false) })
  }, [user?.id])

  if (loading) return <div className="p-12"><Spinner /></div>
  if (error) return <div className="p-12"><ErrorState title="Unable to load dashboard" description={error} /></div>

  const active = incidents.filter((i) => i.status !== "CLOSED" && i.status !== "RESOLVED").length

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-charcoal-900">Responder dashboard</h1>
        <p className="text-charcoal-600">Your assigned tasks and incident overview.</p>
      </div>

      <div className="grid md:grid-cols-3 gap-4">
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm">Assigned tasks</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-charcoal-900">{assignments.length}</div>
            <p className="text-xs text-charcoal-500">assignments for you</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm">Active</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-charcoal-900">{active}</div>
            <p className="text-xs text-charcoal-500">not yet resolved or closed</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm">Role</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-charcoal-900">Responder</div>
            <p className="text-xs text-charcoal-500">Field operations</p>
          </CardContent>
        </Card>
      </div>

      {incidents.length === 0 ? (
        <EmptyState title="No assigned tasks" description="You have no incidents assigned to you." />
      ) : (
        <div className="divide-y divide-charcoal-200">
          {incidents.map((inc) => {
            const asg = assignments.find((a) => a.incident_id === inc.id)
            return (
              <div key={inc.id} className="flex items-center justify-between p-4 hover:bg-charcoal-50 transition-colors group">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <Badge variant="danger" className={statusColor(inc.status)}>{inc.status}</Badge>
                    <Badge variant={inc.severity === "CRITICAL" ? "danger" : inc.severity === "HIGH" || inc.severity === "MEDIUM" ? "warning" : "teal"} className={severityColor(inc.severity)}>{inc.severity}</Badge>
                  </div>
                  <div className="text-sm font-medium text-charcoal-900 truncate">{inc.title}</div>
                  <div className="text-xs text-charcoal-500">{inc.category} &#8226; {formatRelative(inc.created_at)}</div>
                  <div className="text-xs text-charcoal-500">{inc.address ?? "No address"}</div>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant="default">{asg?.status ?? "—"}</Badge>
                  <Button variant="outline" size="sm" onClick={() => {}}>
                    Open
                  </Button>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
