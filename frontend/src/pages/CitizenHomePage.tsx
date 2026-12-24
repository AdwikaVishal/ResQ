import { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { EmptyState, ErrorState } from "@/components/ui/states"
import { Spinner } from "@/components/ui/loader"
import { api } from "@/services/api"
import { useAuth } from "@/contexts/AuthContext"
import type { Incident } from "@/types"
import { formatRelative } from "@/lib/incidents"

export function CitizenHomePage() {
  const { user } = useAuth()
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const navigate = useNavigate()

  useEffect(() => {
    api.getIncidents({ limit: 5, offset: 0 })
      .then((data) => { setIncidents(data.items); setLoading(false) })
      .catch(() => { setError("Unable to load your incidents."); setLoading(false) })
  }, [])

  const activeCount = incidents.filter((i) => i.status !== "CLOSED" && i.status !== "RESOLVED").length
  const verifiedCount = incidents.filter((i) => i.verification_status === "verified").length

  if (loading) return <div className="p-12"><Spinner /></div>
  if (error) return <div className="p-12"><ErrorState title="Unable to load dashboard" description={error} /></div>

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-charcoal-900">Welcome back, {user?.full_name ?? user?.email}</h1>
        <p className="mt-1 text-charcoal-600">Here&rsquo;s a summary of your reported incidents.</p>
      </div>

      <div className="grid md:grid-cols-3 gap-4">
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm">Total reported</CardTitle>
              <div className="text-resq-600">&#128737;</div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-charcoal-900">{incidents.length}</div>
            <p className="text-xs text-charcoal-500">incidents reported by you</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm">Active</CardTitle>
              <div className="text-danger-600">&#128682;</div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-charcoal-900">{activeCount}</div>
            <p className="text-xs text-charcoal-500">not yet resolved or closed</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm">Verified</CardTitle>
              <div className="text-teal-600">&#10003;</div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-charcoal-900">{verifiedCount}</div>
            <p className="text-xs text-charcoal-500">verified by a dispatcher</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Quick actions</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Button variant="default" className="w-full" onClick={() => navigate("/citizen/report")}>
              Report a new incident
            </Button>
            <Button variant="outline" className="w-full" onClick={() => navigate("/citizen/incidents")}>
              View all my incidents
            </Button>
            <Button variant="outline" className="w-full">Voice report (Voqalize)</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Latest activity</CardTitle>
          </CardHeader>
          <CardContent>
            {!incidents.length ? (
              <EmptyState title="No incidents yet" description="Report your first incident to get started." />
            ) : (
              <div className="space-y-4">
                {incidents.slice(0, 5).map((inc) => (
                  <div key={inc.id} className="flex items-center gap-3 py-2 border-b border-charcoal-100 last:border-0">
                    <Badge variant={inc.verification_status === "verified" ? "success" : "default"}>{inc.status}</Badge>
                    <div className="flex-1 min-w-0">
                      <div className="text-sm font-medium text-charcoal-900 truncate">{inc.title}</div>
                      <div className="text-xs text-charcoal-500">{inc.category} &#8226; {formatRelative(inc.created_at)}</div>
                    </div>
                    <a href={`/citizen/incidents/${inc.id}`} className="text-xs text-resq-600 hover:underline">View</a>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
