import { useEffect, useState } from "react"
import { MapView } from "@/components/map/IncidentMap"
import { api } from "@/services/api"
import { useAuth } from "@/contexts/AuthContext"
import { Spinner } from "@/components/ui/loader"
import { ErrorState } from "@/components/ui/states"
import type { Incident, Resource } from "@/types"

export function CommandMapPage() {
  const { user } = useAuth()
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [resources, setResources] = useState<Resource[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    setLoading(true)
    Promise.all([
      api.getIncidents({ limit: 100, offset: 0 }),
      api.getResources({ limit: 100, offset: 0 }),
    ])
      .then(([incRes, resRes]) => {
        setIncidents(incRes.items)
        setResources(resRes.items)
        setLoading(false)
      })
      .catch((err: any) => {
        setError(err?.message || "Unable to load map data.")
        setLoading(false)
      })
  }, [])

  if (loading) return <div className="h-full flex items-center justify-center"><Spinner /></div>
  if (error) return <div className="h-full flex items-center justify-center"><ErrorState title="Unable to load map" description={error} /></div>

  return (
    <div className="h-full w-full">
      <MapView incidents={incidents} resources={resources} role={user?.role} />
    </div>
  )
}
