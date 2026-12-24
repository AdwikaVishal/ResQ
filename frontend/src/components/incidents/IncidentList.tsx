import { useState, useMemo } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { EmptyState, ErrorState } from "@/components/ui/states"
import { Spinner } from "@/components/ui/loader"
import type { Incident } from "@/types"
import { IncidentCard } from "@/components/incidents/IncidentCard"
import { INCIDENT_STATUSES, INCIDENT_SEVERITIES, INCIDENT_CATEGORIES } from "@/lib/incidents"

interface IncidentListProps {
  incidents: Incident[]
  total: number
  limit: number
  offset: number
  loading: boolean
  error: string | null
  onRetry?: () => void
  onItemClick?: (id: string) => void
  role?: string
}

export function IncidentList({
  incidents,
  total,
  limit,
  offset,
  loading,
  error,
  onRetry,
  onItemClick,
  role,
}: IncidentListProps) {
  const [search, setSearch] = useState("")
  const [statusFilter, setStatusFilter] = useState<string | null>(null)
  const [severityFilter, setSeverityFilter] = useState<string | null>(null)
  const [categoryFilter, setCategoryFilter] = useState<string | null>(null)
  const [page, setPage] = useState(1)

  const filtered = useMemo(() => {
    return incidents.filter((i) => {
      const matchSearch = search
        ? (i.title + " " + (i.description ?? "") + " " + (i.address ?? "")).toLowerCase().includes(search.toLowerCase())
        : true
      const matchStatus = statusFilter ? i.status === statusFilter : true
      const matchSeverity = severityFilter ? i.severity === severityFilter : true
      const matchCategory = categoryFilter ? i.category === categoryFilter : true
      return matchSearch && matchStatus && matchSeverity && matchCategory
    })
  }, [incidents, search, statusFilter, severityFilter, categoryFilter])

  const sorted = useMemo(() => {
    return [...filtered]
  }, [filtered])

  const totalPages = Math.max(1, Math.ceil(total / limit))
  const currentPage = Math.min(Math.max(1, page), totalPages)

  if (loading) return <Spinner />
  if (error) return <ErrorState title="Unable to load incidents" description={error} onRetry={onRetry} />

  if (sorted.length === 0) {
    return (
      <EmptyState
        title="No incidents found"
        description="Try adjusting your filters or search."
        action={
          <Button variant="outline" onClick={() => { setSearch(""); setStatusFilter(null); setSeverityFilter(null); setCategoryFilter(null) }}>
            Clear filters
          </Button>
        }
      />
    )
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex flex-col sm:flex-row gap-3">
          <Input
            placeholder="Search title, description, address…"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            className="w-full sm:w-80"
          />
          <Button variant="outline" size="sm" onClick={() => setPage(1)}>
            Filters
          </Button>
        </div>
        <div className="flex items-center gap-2 text-xs text-charcoal-500">
          Showing <span className="font-semibold text-charcoal-900">{Math.min(offset + 1, total)}</span>{" - "}
          <span className="font-semibold text-charcoal-900">{Math.min(offset + limit, total)}</span> of{" "}
          <span className="font-semibold text-charcoal-900">{total}</span>
        </div>
      </div>

      <div className="grid gap-3">
        {sorted.map((incident) => (
          <IncidentCard
            key={incident.id}
            incident={incident}
            onClick={onItemClick}
            role={role}
          />
        ))}
      </div>

      <div className="flex items-center justify-between px-4 py-3 border-t border-charcoal-200">
        <div className="flex items-center gap-2">
          <Badge variant="default">{sorted.length} of {total}</Badge>
          <Badge variant="default">{currentPage} / {totalPages}</Badge>
        </div>
        <div className="flex items-center gap-1">
          <Button
            variant="outline"
            size="sm"
            disabled={currentPage <= 1}
            onClick={() => setPage(currentPage - 1)}
          >
            Prev
          </Button>
          <Button
            variant="outline"
            size="sm"
            disabled={currentPage >= totalPages}
            onClick={() => setPage(currentPage + 1)}
          >
            Next
          </Button>
        </div>
      </div>

      <div className="mt-4 border border-charcoal-200 rounded-lg p-4">
        <div className="flex flex-col sm:flex-row gap-2">
          <div className="flex-1">
            <label className="block text-xs font-medium text-charcoal-500 mb-1">Status</label>
            <div className="flex gap-1 flex-wrap">
              {INCIDENT_STATUSES.map((s) => (
                <Button
                  key={s.value}
                  variant="outline"
                  size="sm"
                  onClick={() => setStatusFilter(statusFilter === s.value ? null : s.value)}
                  className={`${statusFilter === s.value ? "bg-charcoal-900 text-white border-charcoal-900" : ""}`}
                >
                  {s.label}
                </Button>
              ))}
            </div>
          </div>
          <div className="flex-1">
            <label className="block text-xs font-medium text-charcoal-500 mb-1">Severity</label>
            <div className="flex gap-1 flex-wrap">
              {INCIDENT_SEVERITIES.map((s) => (
                <Button
                  key={s.value}
                  variant="outline"
                  size="sm"
                  onClick={() => setSeverityFilter(severityFilter === s.value ? null : s.value)}
                  className={`${severityFilter === s.value ? "bg-charcoal-900 text-white border-charcoal-900" : ""}`}
                >
                  {s.label}
                </Button>
              ))}
            </div>
          </div>
          <div className="flex-1">
            <label className="block text-xs font-medium text-charcoal-500 mb-1">Category</label>
            <div className="flex gap-1 flex-wrap">
              {INCIDENT_CATEGORIES.map((c) => (
                <Button
                  key={c.value}
                  variant="outline"
                  size="sm"
                  onClick={() => setCategoryFilter(categoryFilter === c.value ? null : c.value)}
                  className={`${categoryFilter === c.value ? "bg-charcoal-900 text-white border-charcoal-900" : ""}`}
                >
                  {c.label}
                </Button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
