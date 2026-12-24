import { useCallback, useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { ErrorState } from "@/components/ui/states"
import { Spinner } from "@/components/ui/loader"
import { api } from "@/services/api"
import { useAuth } from "@/contexts/AuthContext"
import type { DashboardSummary } from "@/types"
import { severityColor } from "@/lib/incidents"

export function CommandDashboardPage() {
  const { user } = useAuth()
  const [summary, setSummary] = useState<DashboardSummary | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(() => {
    setLoading(true)
    api.getDashboardSummary()
      .then((d) => { setSummary(d); setLoading(false); setError(null) })
      .catch((err: any) => { setError(err?.message || "Unable to load dashboard summary."); setLoading(false) })
  }, [])

  useEffect(() => { load() }, [load])

  if (loading) return <div className="p-12"><Spinner /></div>
  if (error) return <div className="p-12"><ErrorState title="Unable to load dashboard" description={error} /></div>

  const byStatus = summary?.by_status ?? {}
  const bySeverity = summary?.by_severity ?? {}
  const critical = bySeverity["CRITICAL"] ?? 0
  const high = bySeverity["HIGH"] ?? 0
  const unverified = summary?.unverified_count ?? 0
  const proposed = summary?.proposed_assignments ?? 0
  const available = summary?.available_resources ?? 0

  const METRICS = [
    { label: "Total incidents", value: summary?.total_incidents ?? 0, sub: "reported across all roles", color: "resq" },
    { label: "Critical + High", value: critical + high, sub: "require immediate attention", color: "danger" },
    { label: "Unverified", value: unverified, sub: "awaiting dispatcher review", color: "amber" },
    { label: "Active", value: (byStatus["ASSIGNED"] ?? 0) + (byStatus["IN_PROGRESS"] ?? 0), sub: "assigned or in progress", color: "teal" },
    { label: "Proposed assignments", value: proposed, sub: "awaiting dispatcher approval", color: "resq" },
    { label: "Available resources", value: available, sub: "ready for dispatch", color: "teal" },
  ]

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-charcoal-900">Command Center</h1>
          <p className="text-charcoal-600">Operational overview for dispatchers. All metrics are live from the backend.</p>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs font-medium text-charcoal-500 uppercase tracking-wider">
            Role: {user?.role}
          </span>
          <Button variant="outline" size="sm" onClick={load}>
            Refresh
          </Button>
        </div>
      </div>

      <div className="grid md:grid-cols-3 lg:grid-cols-6 gap-4">
        {METRICS.map((m) => (
          <Card key={m.label}>
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <CardTitle className="text-sm">{m.label}</CardTitle>
                <div className={`text-${m.color === "danger" ? "danger-600" : m.color === "amber" ? "amber-600" : m.color === "teal" ? "teal-600" : "resq-600"}`}>
                  &#9632;
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-charcoal-900">{m.value}</div>
              <p className="text-xs text-charcoal-500">{m.sub}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Incidents by status</CardTitle>
          </CardHeader>
          <CardContent className="pb-0">
            <div className="space-y-3">
              {Object.entries(byStatus).map(([status, count]) => (
                <div key={status} className="flex items-center justify-between py-2 border-b border-charcoal-100 last:border-0">
                  <div className="text-sm text-charcoal-700 capitalize">{status.replace(/_/g, " ")}</div>
                  <div className="text-sm font-semibold text-charcoal-900">{count}</div>
                </div>
              ))}
              {Object.keys(byStatus).length === 0 && <p className="text-sm text-charcoal-500">No data.</p>}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Incidents by severity</CardTitle>
          </CardHeader>
          <CardContent className="pb-0">
            <div className="space-y-3">
              {Object.entries(bySeverity).map(([sev, count]) => (
                <div key={sev} className="flex items-center justify-between py-2 border-b border-charcoal-100 last:border-0">
                  <Badge variant="danger" className={severityColor(sev)}>{sev}</Badge>
                  <div className="text-sm font-semibold text-charcoal-900">{count}</div>
                </div>
              ))}
              {Object.keys(bySeverity).length === 0 && <p className="text-sm text-charcoal-500">No data.</p>}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Incidents by category</CardTitle>
          </CardHeader>
          <CardContent className="pb-0">
            <div className="space-y-3">
              {Object.entries(summary?.by_category ?? {}).map(([cat, count]) => (
                <div key={cat} className="flex items-center justify-between py-2 border-b border-charcoal-100 last:border-0">
                  <div className="text-sm text-charcoal-700 capitalize">{cat.replace(/_/g, " ")}</div>
                  <div className="text-sm font-semibold text-charcoal-900">{count}</div>
                </div>
              ))}
              {Object.keys(summary?.by_category ?? {}).length === 0 && <p className="text-sm text-charcoal-500">No data.</p>}
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>About this data</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-charcoal-600 leading-relaxed">
            All figures are computed server-side from the incident, resource, and assignment tables.
            Citizens see only their own incidents; dispatchers and responders see the full operational picture.
            Assignments are <strong>simulated demonstration operations</strong> and do not represent real-world dispatches.
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
