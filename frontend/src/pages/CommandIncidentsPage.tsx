import { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"
import { EmptyState, ErrorState } from "@/components/ui/states"
import { Spinner } from "@/components/ui/loader"
import { api } from "@/services/api"
import { useAuth } from "@/contexts/AuthContext"
import { IncidentList } from "@/components/incidents/IncidentList"

export function CommandIncidentsPage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [data, setData] = useState<{ items: any[]; total: number; limit: number; offset: number } | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    api.getIncidents({ limit: 50, offset: 0 })
      .then((d) => { setData(d); setLoading(false) })
      .catch((err: any) => { setError(err?.message || "Unable to load incidents."); setLoading(false) })
  }, [])

  if (loading) return <div className="p-12"><Spinner /></div>
  if (error) return <div className="p-12"><ErrorState title="Unable to load incidents" description={error} /></div>

  const items = data?.items ?? []
  const total = data?.total ?? 0

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-charcoal-900">Incident management</h1>
          <p className="text-charcoal-600">Review, verify, and coordinate all reported incidents.</p>
        </div>
      </div>

      {total === 0 ? (
        <EmptyState title="No incidents" description="There are no reported incidents." />
      ) : (
        <IncidentList
          incidents={items}
          total={total}
          limit={data?.limit ?? 50}
          offset={data?.offset ?? 0}
          loading={false}
          error={null}
          onItemClick={(id) => navigate(`/command/incidents/${id}`)}
          role={user?.role}
        />
      )}
    </div>
  )
}
