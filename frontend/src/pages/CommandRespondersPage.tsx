import { useEffect, useState } from "react"
import { Badge } from "@/components/ui/badge"
import { EmptyState, ErrorState } from "@/components/ui/states"
import { Spinner } from "@/components/ui/loader"
import { api } from "@/services/api"
import type { Responder } from "@/types"

export function CommandRespondersPage() {
  const [responders, setResponders] = useState<Responder[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [availability, setAvailability] = useState("")

  useEffect(() => {
    setLoading(true)
    api.getResponders({ availability: availability || undefined })
      .then((list) => { setResponders(list); setLoading(false) })
      .catch((err: any) => { setError(err?.message || "Unable to load responders."); setLoading(false) })
  }, [availability])

  if (loading) return <div className="p-12"><Spinner /></div>
  if (error) return <div className="p-12"><ErrorState title="Unable to load responders" description={error} /></div>

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-charcoal-900">Responder management</h1>
          <p className="text-charcoal-600">View responder profiles and availability.</p>
        </div>
      </div>

      <div className="flex gap-2">
        <select
          value={availability}
          onChange={(e) => setAvailability(e.target.value)}
          className="rounded-md border border-charcoal-200 bg-charcoal-50 text-sm px-2 py-1.5 focus:ring-2 focus:ring-resq-600 outline-none"
        >
          <option value="">All availability</option>
          <option value="available">Available</option>
          <option value="busy">Busy</option>
          <option value="off_duty">Off duty</option>
        </select>
      </div>

      {responders.length === 0 ? (
        <EmptyState title="No responders" description="No responder profiles found." />
      ) : (
        <div className="divide-y divide-charcoal-200">
          {responders.map((r) => (
            <div key={r.id} className="flex items-center justify-between p-4 hover:bg-charcoal-50 transition-colors">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-charcoal-200 flex items-center justify-center">
                  {r.full_name?.charAt(0) ?? "?"}
                </div>
                <div>
                  <div className="text-sm font-semibold text-charcoal-900">{r.full_name ?? r.email}</div>
                  <div className="text-xs text-charcoal-500">{r.email}</div>
                  <div className="text-xs text-charcoal-400">{r.skills.join(", ") || "No skills listed"}</div>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <Badge variant={r.availability === "available" ? "success" : r.availability === "busy" ? "warning" : "default"}>
                  {r.availability}
                </Badge>
                <Badge variant="default">{r.capacity != null ? `Capacity: ${r.capacity}` : "Capacity: —"}</Badge>
                <Badge variant={r.is_active ? "success" : "default"}>{r.is_active ? "Active" : "Inactive"}</Badge>
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="text-xs text-charcoal-400 text-center">
        {responders.length} responder(s)
      </div>
    </div>
  )
}
