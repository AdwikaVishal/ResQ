import { useCallback, useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { EmptyState, ErrorState } from "@/components/ui/states"
import { Spinner } from "@/components/ui/loader"
import { api } from "@/services/api"
import { useAuth } from "@/contexts/AuthContext"
import type { Resource, ResourceCreateInput } from "@/types"

export function CommandResourcesPage() {
  const { user } = useAuth()
  const isDispatcher = user?.role === "DISPATCHER"
  const [resources, setResources] = useState<Resource[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [filters, setFilters] = useState({ type: "", status: "", lat: "", lon: "", radius_km: "" })
  const [createOpen, setCreateOpen] = useState(false)
  const [createForm, setCreateForm] = useState<ResourceCreateInput>({ name: "", type: "", address: "", status: "available", capacity: undefined, location: null })
  const [creating, setCreating] = useState(false)
  const [createError, setCreateError] = useState("")

  const load = useCallback(() => {
    setLoading(true)
    const params: any = { limit: 100, offset: 0 }
    if (filters.type) params.type = filters.type
    if (filters.status) params.status = filters.status
    if (filters.lat && filters.lon && filters.radius_km) {
      params.lat = parseFloat(filters.lat)
      params.lon = parseFloat(filters.lon)
      params.radius_km = parseFloat(filters.radius_km)
    }
    api.getResources(params)
      .then((d) => { setResources(d.items); setTotal(d.total); setLoading(false); setError(null) })
      .catch((err: any) => { setError(err?.message || "Unable to load resources."); setLoading(false) })
  }, [filters])

  useEffect(() => { load() }, [load])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    setCreateError("")
    const payload: ResourceCreateInput = { ...createForm }
    if (!payload.location) delete payload.location
    if (payload.capacity == null) delete payload.capacity
    try {
      const res = await api.createResource(payload)
      setResources((prev) => [res, ...prev])
      setTotal(total + 1)
      setCreateOpen(false)
      setCreateForm({ name: "", type: "", address: "", status: "available", capacity: undefined, location: null })
    } catch (err: any) {
      setCreateError(err?.message || "Failed to create resource.")
    } finally {
      setCreating(false)
    }
  }

  if (loading) return <div className="p-12"><Spinner /></div>
  if (error) return <div className="p-12"><ErrorState title="Unable to load resources" description={error} /></div>

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-charcoal-900">Resource registry</h1>
          <p className="text-charcoal-600">Track available resources and run proximity searches near incidents.</p>
        </div>
        {isDispatcher && (
          <Button variant="default" onClick={() => setCreateOpen(true)}>Add resource</Button>
        )}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Filters &amp; proximity search</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 pt-0">
          <div className="grid md:grid-cols-4 gap-3">
            <Input label="Type" value={filters.type} onChange={(e) => setFilters({ ...filters, type: e.target.value })} />
            <Input label="Status" value={filters.status} onChange={(e) => setFilters({ ...filters, status: e.target.value })} />
            <Input label="Lat" type="number" step="any" value={filters.lat} onChange={(e) => setFilters({ ...filters, lat: e.target.value })} />
            <Input label="Lon" type="number" step="any" value={filters.lon} onChange={(e) => setFilters({ ...filters, lon: e.target.value })} />
            <Input label="Radius (km)" type="number" step="any" value={filters.radius_km} onChange={(e) => setFilters({ ...filters, radius_km: e.target.value })} />
          </div>
          <div className="flex items-end gap-2">
            <Button variant="outline" size="sm" onClick={load}>Search</Button>
            <Button variant="outline" size="sm" onClick={() => setFilters({ type: "", status: "", lat: "", lon: "", radius_km: "" })}>Clear</Button>
          </div>
        </CardContent>
      </Card>

      {resources.length === 0 ? (
        <EmptyState title="No resources found" description="Try adjusting filters or add a resource." />
      ) : (
        <div className="grid md:grid-cols-3 gap-4">
          {resources.map((res) => (
            <Card key={res.id} className="hover:shadow-operational transition-shadow">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-base">{res.name}</CardTitle>
                  <Badge variant="success">{res.status}</Badge>
                </div>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="text-sm text-charcoal-700">{res.type}</div>
                {res.address && <div className="text-xs text-charcoal-500">{res.address}</div>}
                {res.capacity != null && (
                  <div className="text-xs text-charcoal-500">Capacity: {res.capacity}</div>
                )}
                <div className="text-xs text-charcoal-400">{res.id}</div>
                {isDispatcher && (
                  <Button variant="outline" size="sm" className="w-full mt-3" onClick={() => alert("Update resource (PATCH) — implement inline edit")}>
                    Update
                  </Button>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <div className="text-xs text-charcoal-400 text-center">
        {total} resource(s) &#8226; synthetic demonstration data around Bengaluru
      </div>

      {createOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center" style={{ backgroundColor: "rgba(0,0,0,0.4)" }}>
          <Card className="w-full max-w-md bg-white shadow-xl">
            <CardHeader>
              <CardTitle>Add resource</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {createError && <div className="text-xs text-danger-600">{createError}</div>}
              <Input label="Name" value={createForm.name} onChange={(e) => setCreateForm({ ...createForm, name: e.target.value })} />
              <Input label="Type (e.g. ambulance, shelter)" value={createForm.type} onChange={(e) => setCreateForm({ ...createForm, type: e.target.value })} />
              <Input label="Address" value={createForm.address} onChange={(e) => setCreateForm({ ...createForm, address: e.target.value })} />
              <Input label="Capacity (number)" type="number" value={createForm.capacity ?? ""} onChange={(e) => setCreateForm({ ...createForm, capacity: e.target.value ? parseInt(e.target.value) : undefined })} />
              <select value={createForm.status} onChange={(e) => setCreateForm({ ...createForm, status: e.target.value })} className="block w-full rounded-md border border-charcoal-200 bg-charcoal-50 text-charcoal-900 focus:ring-2 focus:ring-resq-600 outline-none">
                <option value="available">Available</option>
                <option value="busy">Busy</option>
                <option value="unavailable">Unavailable</option>
              </select>
            </CardContent>
            <CardContent className="pb-0 pt-4">
              <div className="flex items-center gap-2">
                <Button variant="outline" onClick={() => setCreateOpen(false)}>Cancel</Button>
                <Button variant="default" onClick={handleCreate} disabled={creating}>
                  {creating ? "Creating…" : "Create resource"}
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
