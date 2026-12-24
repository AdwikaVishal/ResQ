import { useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { EmptyState, ErrorState } from "@/components/ui/states"
import { Spinner } from "@/components/ui/loader"
import { api } from "@/services/api"
import { useAuth } from "@/contexts/AuthContext"
import type { Incident, IncidentStatus } from "@/types"
import { severityColor, statusColor } from "@/lib/incidents"

const ALLOWED_NEXT: Record<string, string[]> = {
  ASSIGNED: ["IN_PROGRESS", "CLOSED"],
  IN_PROGRESS: ["RESOLVED", "CLOSED"],
  RESOLVED: ["CLOSED"],
}

export function ResponderTasksPage() {
  const { user } = useAuth()
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [statusErrors, setStatusErrors] = useState<Record<string, string>>({})

  useEffect(() => {
    setLoading(true)
    Promise.all([api.getAssignments(), api.getIncidents({ limit: 100, offset: 0 })])
      .then(([asg, inc]) => {
        const mine = asg.filter((a) => a.responder_id === user?.id)
        const ids = [...new Set(mine.map((a) => a.incident_id))]
        setIncidents(inc.items.filter((i) => ids.includes(i.id)))
        setLoading(false)
      })
      .catch((err: any) => { setError(err?.message || "Unable to load tasks."); setLoading(false) })
  }, [user?.id])

  if (loading) return <div className="p-12"><Spinner /></div>
  if (error) return <div className="p-12"><ErrorState title="Unable to load tasks" description={error} /></div>

  const handleStatusChange = async (inc: Incident, next: string) => {
    setStatusErrors({})
    try {
      const updated = await api.updateIncident(inc.id, { status: next as IncidentStatus })
      setIncidents((prev) => prev.map((i) => i.id === updated.id ? updated : i))
    } catch (err: any) {
      setStatusErrors({ [inc.id]: err?.message || "Failed to update status." })
    }
  }

  if (incidents.length === 0) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-charcoal-900">My tasks</h1>
          <p className="text-charcoal-600">Incidents assigned to you.</p>
        </div>
        <EmptyState title="No assigned tasks" description="You have no incidents assigned to you." />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-charcoal-900">My tasks</h1>
        <p className="text-charcoal-600">Update progress as you respond to incidents.</p>
      </div>

      <div className="divide-y divide-charcoal-200">
        {incidents.map((inc) => {
          const nextStatuses = ALLOWED_NEXT[inc.status] ?? []
          return (
            <div key={inc.id} className="flex flex-col lg:flex-row lg:items-center justify-between p-4 hover:bg-charcoal-50 transition-colors">
              <div className="flex-1 min-w-0">
                <div className="flex flex-wrap gap-2 mb-2">
                  <Badge variant="danger" className={statusColor(inc.status)}>{inc.status}</Badge>
                  <Badge variant={inc.severity === "CRITICAL" ? "danger" : inc.severity === "HIGH" || inc.severity === "MEDIUM" ? "warning" : "teal"} className={severityColor(inc.severity)}>{inc.severity}</Badge>
                  <Badge variant={inc.verification_status === "verified" ? "success" : "default"}>{inc.verification_status}</Badge>
                </div>
                <div className="text-sm font-medium text-charcoal-900 truncate">{inc.title}</div>
                <div className="text-xs text-charcoal-500">{inc.category} &#8226; {inc.address ?? "No address"}</div>
              </div>
              <div className="flex items-center gap-2 mt-3 lg:mt-0">
                {nextStatuses.length > 0 ? (
                  <>
                    {nextStatuses.map((next) => (
                      <Button
                        key={next}
                        variant="outline"
                        size="sm"
                        onClick={() => handleStatusChange(inc, next)}
                      >
                        {next}
                      </Button>
                    ))}
                    {statusErrors[inc.id] && (
                      <span className="text-xs text-danger-600">{statusErrors[inc.id]}</span>
                    )}
                  </>
                ) : (
                  <Badge variant="default">No further transitions</Badge>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
