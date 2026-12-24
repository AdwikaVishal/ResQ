import { useState, useCallback } from "react"
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet"
import "leaflet/dist/leaflet.css"
import L from "leaflet"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { useNavigate } from "react-router-dom"
import { Card, CardContent, CardTitle } from "@/components/ui/card"
import type { Incident, Resource } from "@/types"
import { severityColor, statusColor } from "@/lib/incidents"

const BENGALURU = [12.9716, 77.5946] as [number, number]

const severityIconColor: Record<string, string> = {
  CRITICAL: "#dc2626",
  HIGH: "#f59e0b",
  MEDIUM: "#f59e0b",
  LOW: "#14b8a6",
  UNKNOWN: "#6b7280",
}

function markerIcon(severity: string, selected: boolean) {
  const color = severityIconColor[severity] ?? "#6b7280"
  const size = selected ? 36 : 28
  return L.divIcon({
    className: "resq-marker",
    html: `<div style="background:${color};width:${size}px;height:${size}px;border-radius:50%;border:3px solid white;box-shadow:0 2px 6px rgba(0,0,0,0.3);display:flex;align-items:center;justify-content:center;font-size:10px;color:white;font-weight:bold;">&#9632;</div>`,
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
    popupAnchor: [0, -(selected ? 20 : 16)],
  }) as unknown as L.Icon
}

interface IncidentMapProps {
  incidents: Incident[]
  resources: Resource[]
  selectedId: string | null
  onSelect: (id: string | null) => void
  onViewDetails?: (id: string) => void
}

export function IncidentMap({
  incidents,
  resources,
  selectedId,
  onSelect,
  onViewDetails,
}: IncidentMapProps) {
  const [mapCenter, setMapCenter] = useState<[number, number]>(BENGALURU)
  const [zoom, setZoom] = useState(12)

  const filteredIncidents = useCallback(() => {
    return incidents
  }, [incidents])

  const flyTo = useCallback((lat: number, lon: number) => {
    setMapCenter([lat, lon] as [number, number])
    setZoom(15)
  }, [])

  const centerOnIncident = useCallback((inc: Incident) => {
    const coords = inc.location?.coordinates
    if (coords) flyTo(coords[1] as number, coords[0] as number)
    onSelect(inc.id)
  }, [flyTo, onSelect])

  return (
    <div className="h-full w-full rounded-xl border border-charcoal-200 overflow-hidden">
      <MapContainer
        center={mapCenter}
        zoom={zoom}
        style={{ height: "100%", width: "100%" }}
        scrollWheelZoom={false}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {filteredIncidents().map((inc) => {
          const coords = inc.location?.coordinates
          const isSelected = selectedId === inc.id
          if (!coords) return null
          return (
            <Marker
              key={inc.id}
              position={[coords[1] as number, coords[0] as number]}
              icon={markerIcon(inc.severity, isSelected)}
              eventHandlers={{
                click: () => centerOnIncident(inc),
              }}
            >
              <Popup>
                <div className="min-w-[180px]">
                  <div className="font-semibold text-charcoal-900 text-sm">{inc.title}</div>
                  <div className="flex gap-2 mt-1">
                    <Badge variant="danger" className={severityColor(inc.severity)}>{inc.severity}</Badge>
                    <Badge variant={inc.verification_status === "verified" ? "success" : "default"}>{inc.status}</Badge>
                  </div>
                  <div className="mt-2 text-xs text-charcoal-600">{inc.address ?? ""}</div>
                  <Button
                    variant="outline"
                    size="sm"
                    className="w-full mt-2"
                    onClick={(e) => { e.stopPropagation(); centerOnIncident(inc) }}
                  >
                    View details
                  </Button>
                  {onViewDetails && (
                    <Button
                      variant="default"
                      size="sm"
                      className="w-full mt-1"
                      onClick={(e) => { e.stopPropagation(); onViewDetails(inc.id) }}
                    >
                      Open incident
                    </Button>
                  )}
                </div>
              </Popup>
            </Marker>
          )
        })}
        {resources.map((res) => {
          const coords = res.location?.coordinates
          if (!coords) return null
          return (
            <Marker
              key={res.id}
              position={[coords[1] as number, coords[0] as number]}
              icon={L.divIcon({
                className: "resq-resource-marker",
                html: `<div style="background:#14b8a6;width:24px;height:24px;border-radius:50%;border:2px solid white;box-shadow:0 2px 6px rgba(0,0,0,0.3);display:flex;align-items:center;justify-content:center;font-size:10px;color:white;font-weight:bold;">R</div>`,
                iconSize: [24, 24],
                iconAnchor: [12, 12],
                popupAnchor: [0, -14],
              }) as unknown as L.Icon}
              eventHandlers={{
                click: (e: any) => {
                  e.originalEvent?.stopPropagation?.()
                  flyTo(coords[1] as number, coords[0] as number)
                  onSelect(null)
                },
              }}
            >
              <Popup>
                <div className="min-w-[160px]">
                  <div className="font-semibold text-charcoal-900 text-sm">{res.name}</div>
                  <div className="mt-1 text-xs text-charcoal-600">{res.type}</div>
                  <div className="mt-1 text-xs text-charcoal-600">{res.status}</div>
                  {res.address && <div className="mt-1 text-xs text-charcoal-600">{res.address}</div>}
                </div>
              </Popup>
            </Marker>
          )
        })}
      </MapContainer>
      <div className="absolute top-4 left-4 z-10 flex flex-col gap-2">
        <Button variant="secondary" size="sm" onClick={() => { setMapCenter(BENGALURU); setZoom(12); onSelect(null) }}>
          Reset view
        </Button>
      </div>
    </div>
  )
}

interface MapViewProps {
  incidents: Incident[]
  resources: Resource[]
  role?: string
}

export function MapView({ incidents, resources, role }: MapViewProps) {
  const navigate = useNavigate()
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [categoryFilter, setCategoryFilter] = useState<string | null>(null)
  const [statusFilter, setStatusFilter] = useState<string | null>(null)

  const selected = incidents.find((i) => i.id === selectedId)

  const categories = [...new Set(incidents.map((i) => i.category))]
  const statuses = [...new Set(incidents.map((i) => i.status))]

  return (
    <div className="flex flex-col h-full">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 px-4 py-3 border-b border-charcoal-200 bg-charcoal-50">
        <div className="flex items-center gap-2 text-sm">
          <span className="font-semibold text-charcoal-900">Incident map</span>
          <span className="text-xs text-charcoal-400">&#8226; Bengaluru (synthetic demonstration data)</span>
        </div>
        <div className="flex items-center gap-2">
          <select
            value={categoryFilter ?? ""}
            onChange={(e) => setCategoryFilter(e.target.value || null)}
            className="rounded-md border border-charcoal-200 bg-charcoal-50 text-sm px-2 py-1.5 focus:ring-2 focus:ring-resq-600 outline-none"
          >
            <option value="">All categories</option>
            {categories.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
          <select
            value={statusFilter ?? ""}
            onChange={(e) => setStatusFilter(e.target.value || null)}
            className="rounded-md border border-charcoal-200 bg-charcoal-50 text-sm px-2 py-1.5 focus:ring-2 focus:ring-resq-600 outline-none"
          >
            <option value="">All statuses</option>
            {statuses.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <Button variant="outline" size="sm" onClick={() => { setCategoryFilter(null); setStatusFilter(null); setSelectedId(null) }}>
            Clear
          </Button>
        </div>
      </div>

      <div className="flex-1 relative">
        <IncidentMap
          incidents={incidents.filter((i) => {
            if (categoryFilter && i.category !== categoryFilter) return false
            if (statusFilter && i.status !== statusFilter) return false
            return true
          })}
          resources={resources}
          selectedId={selectedId}
          onSelect={setSelectedId}
          onViewDetails={(id) => { setSelectedId(null); navigate(`/command/incidents/${id}`) }}
        />
        {selected && (
          <div className="absolute bottom-4 left-4 right-4 w-full max-w-md z-20">
            <CardPanel incident={selected} role={role} onClose={() => setSelectedId(null)} navigate={navigate} />
          </div>
        )}
      </div>
    </div>
  )
}

function CardPanel({ incident, role, onClose, navigate }: { incident: Incident; role?: string; onClose: () => void; navigate: (to: string) => void }) {
  const isDispatcher = role === "DISPATCHER"
  return (
    <Card className="shadow-lg">
      <div className="flex items-center justify-between p-4 border-b border-charcoal-200">
        <CardTitle className="text-base">{incident.title}</CardTitle>
        <Button variant="ghost" size="sm" onClick={onClose}>&#10006;</Button>
      </div>
      <CardContent className="p-4 space-y-3">
        <div className="flex gap-2">
          <Badge variant="danger" className={statusColor(incident.status)}>{incident.status}</Badge>
          <Badge variant={incident.severity === "CRITICAL" ? "danger" : incident.severity === "HIGH" || incident.severity === "MEDIUM" ? "warning" : "teal"} className={severityColor(incident.severity)}>{incident.severity}</Badge>
          <Badge variant={incident.verification_status === "verified" ? "success" : "default"}>{incident.verification_status}</Badge>
        </div>
        <p className="text-sm text-charcoal-600">{incident.description ?? "No description."}</p>
        <p className="text-xs text-charcoal-500">{incident.address ?? "No address"}</p>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" className="flex-1" onClick={() => { onClose(); navigate(`/command/incidents/${incident.id}`) }}>
            View details
          </Button>
          {isDispatcher && incident.verification_status !== "verified" && (
            <Button variant="destructive" size="sm" className="flex-1" onClick={() => { onClose(); navigate(`/command/incidents/${incident.id}`) }}>
              Verify
            </Button>
          )}
        </div>
      </CardContent>
    </Card>
  )
}
