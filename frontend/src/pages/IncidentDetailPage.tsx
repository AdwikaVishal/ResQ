import { useCallback, useEffect, useState } from "react"
import { Link, useParams } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Alert } from "@/components/ui/states"
import { Badge } from "@/components/ui/badge"
import { Spinner } from "@/components/ui/loader"
import { api } from "@/services/api"
import { useAuth } from "@/contexts/AuthContext"
import type { Incident, IncidentStatus, IncidentUpdateRecord } from "@/types"
import { statusColor, severityColor, formatDateTime, formatRelative } from "@/lib/incidents"

export function IncidentDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { user } = useAuth()
  const [incident, setIncident] = useState<Incident | null>(null)
  const [updates, setUpdates] = useState<IncidentUpdateRecord[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [statusError, setStatusError] = useState<string | null>(null)
  const [newStatus, setNewStatus] = useState("")
  const [updateNote, setUpdateNote] = useState("")

  const load = useCallback(() => {
    if (!id) return
    setLoading(true)
    api.getIncident(id)
      .then((inc) => { setIncident(inc); setLoading(false); setNewStatus(inc.status) })
      .catch((err: any) => { setError(err?.message || "Unable to load incident."); setLoading(false) })
  }, [id])

  useEffect(() => { load() }, [load])

  if (loading) return <div className="p-12"><Spinner /></div>
  if (error) return <div className="p-12"><Alert variant="error">{error}</Alert></div>
  if (!incident) return <div className="p-12">Incident not found.</div>

  const isDispatcher = user?.role === "DISPATCHER"
  const isOwner = user?.id === incident.reporter_id
  const canEditStatus = isDispatcher
  const canVerify = isDispatcher && incident.verification_status !== "verified"

  const handleStatusChange = async (e: React.FormEvent) => {
    e.preventDefault()
    setStatusError(null)
    if (!newStatus || newStatus === incident.status) return
    try {
      const inc = await api.updateIncident(incident.id, { status: newStatus as IncidentStatus })
      setIncident(inc)
      setNewStatus(inc.status)
      setUpdateNote("")
    } catch (err: any) {
      setStatusError(err?.message || "Failed to update status.")
    }
  }

  const handleVerify = async () => {
    setStatusError(null)
    try {
      const inc = await api.verifyIncident(incident.id)
      setIncident(inc)
    } catch (err: any) {
      setStatusError(err?.message || "Failed to verify incident.")
    }
  }

  const handleAddUpdate = async (e: React.FormEvent) => {
    e.preventDefault()
    setStatusError(null)
    try {
      const record = await api.addIncidentUpdate(incident.id, undefined, updateNote || undefined)
      setUpdates((prev) => [record, ...prev])
      setUpdateNote("")
      // reload to reflect any status change
      load()
    } catch (err: any) {
      setStatusError(err?.message || "Failed to add update.")
    }
  }

  const coordinates = incident.location?.coordinates
  const lat = coordinates ? coordinates[1] : null
  const lon = coordinates ? coordinates[0] : null

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-charcoal-900">Incident details</h1>
          <p className="text-charcoal-600">Reference {incident.id}</p>
        </div>
        <div className="flex items-center gap-2">
          <Link to="/command/incidents" className="text-sm text-resq-600 hover:underline">Back to incidents</Link>
        </div>
      </div>

      {statusError && <Alert variant="error">{statusError}</Alert>}

      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>{incident.title}</CardTitle>
              <div className="flex items-center gap-2 mt-2">
                <Badge variant="danger" className={statusColor(incident.status)}>{incident.status}</Badge>
                <Badge variant={incident.severity === "CRITICAL" ? "danger" : incident.severity === "HIGH" || incident.severity === "MEDIUM" ? "warning" : "teal"} className={severityColor(incident.severity)}>{incident.severity}</Badge>
                <Badge variant={incident.verification_status === "verified" ? "success" : "default"}>{incident.verification_status}</Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <div className="text-xs font-medium text-charcoal-500">Category</div>
                  <div className="text-sm text-charcoal-900 capitalize">{incident.category}</div>
                </div>
                <div>
                  <div className="text-xs font-medium text-charcoal-500">Reported</div>
                  <div className="text-sm text-charcoal-900">{formatRelative(incident.created_at)}</div>
                </div>
                <div>
                  <div className="text-xs font-medium text-charcoal-500">Reporter</div>
                  <div className="text-sm text-charcoal-900 truncate">{incident.reporter_id}</div>
                </div>
                <div>
                  <div className="text-xs font-medium text-charcoal-500">Assigned responder</div>
                  <div className="text-sm text-charcoal-900">{incident.assigned_responder_id ?? "—"}</div>
                </div>
                <div>
                  <div className="text-xs font-medium text-charcoal-500">Address</div>
                  <div className="text-sm text-charcoal-900">{incident.address ?? "—"}</div>
                </div>
                <div>
                  <div className="text-xs font-medium text-charcoal-500">Location (lat, lon)</div>
                  <div className="text-sm text-charcoal-900">
                    {lat != null && lon != null ? `${lat.toFixed(5)}, ${lon.toFixed(5)}` : "—"}
                  </div>
                </div>
              </div>

              {incident.description && (
                <div className="pt-2 border-t border-charcoal-200">
                  <div className="text-xs font-medium text-charcoal-500">Description</div>
                  <div className="text-sm text-charcoal-900 leading-relaxed">{incident.description}</div>
                </div>
              )}

              {incident.confidence_metadata && (
                <div className="pt-2 border-t border-charcoal-200">
                  <div className="text-xs font-medium text-charcoal-500">Triage rationale</div>
                  <div className="text-sm text-charcoal-900 leading-relaxed">
                    {JSON.stringify(incident.confidence_metadata, null, 2)}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Timeline &amp; updates</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-start gap-3">
                <div className="w-2 h-2 rounded-full bg-resq-600 mt-1" />
                <div>
                  <div className="text-sm font-medium text-charcoal-900">Incident reported</div>
                  <div className="text-xs text-charcoal-500">{formatDateTime(incident.created_at)}</div>
                </div>
              </div>
              {updates.length > 0 ? (
                <div>
                  {updates.map((u) => (
                    <div key={u.id} className="flex items-start gap-3 border-l-2 border-charcoal-200 pl-4 py-2">
                      <div className="w-2 h-2 rounded-full bg-charcoal-400 mt-1" />
                      <div>
                        <div className="text-sm font-medium text-charcoal-900">{u.field_name ?? "Update"}</div>
                        {u.note && <div className="text-sm text-charcoal-700 leading-relaxed">{u.note}</div>}
                        <div className="text-xs text-charcoal-500">{formatDateTime(u.created_at)}</div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-charcoal-500">No updates yet.</p>
              )}
              {isDispatcher || isOwner && (
                <form onSubmit={handleAddUpdate} className="pt-4 border-t border-charcoal-200 space-y-3">
                  <div className="text-xs font-medium text-charcoal-500">Add update note</div>
                  <Input
                    label="Note"
                    placeholder="e.g. Responder on scene, assessing damage…"
                    value={updateNote}
                    onChange={(e) => setUpdateNote(e.target.value)}
                  />
                  <Button type="submit" variant="default" size="sm">Add update</Button>
                </form>
              )}
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          {canEditStatus && (
            <Card>
              <CardHeader>
                <CardTitle>Change status</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <p className="text-xs text-charcoal-500">Server-enforced transitions apply.</p>
                <select
                  value={newStatus}
                  onChange={(e) => setNewStatus(e.target.value)}
                  className="block w-full rounded-md border border-charcoal-200 bg-charcoal-50 text-charcoal-900 focus:ring-2 focus:ring-resq-600 outline-none"
                >
                  {["REPORTED", "UNDER_REVIEW", "VERIFIED", "ASSIGNED", "IN_PROGRESS", "RESOLVED", "CLOSED"].map((s) => (
                    <option key={s} value={s}>{s}</option>
                  ))}
                </select>
                <Button type="button" variant="default" size="sm" onClick={handleStatusChange} disabled={newStatus === incident.status}>
                  Update status
                </Button>
              </CardContent>
            </Card>
          )}

          {canVerify && (
            <Card>
              <CardHeader>
                <CardTitle>Verify incident</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-charcoal-600">Mark this incident as verified after review. This action cannot be undone from this screen.</p>
                <Button variant="destructive" onClick={handleVerify} className="w-full">
                  Mark as verified
                </Button>
              </CardContent>
            </Card>
          )}

          <Card>
            <CardHeader>
              <CardTitle>Actions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Link to={`/command/assignments`}>
                <Button variant="outline" className="w-full" disabled={!isDispatcher}>
                  Prepare assignment
                </Button>
              </Link>
              <Link to={`/command/map`}>
                <Button variant="outline" className="w-full">Show on map</Button>
              </Link>
            </CardContent>
          </Card>

          {!isDispatcher && (
            <Alert variant="info">
              Some actions (verification, status changes, assignments) are restricted to dispatchers.
            </Alert>
          )}
        </div>
      </div>
    </div>
  )
}
