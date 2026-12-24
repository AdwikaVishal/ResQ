import { Link } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from "@/components/ui/card"
import type { Incident } from "@/types"
import { statusColor, formatRelative } from "@/lib/incidents"

interface IncidentCardProps {
  incident: Incident
  onClick?: (id: string) => void
  showActions?: boolean
  role?: string
}

export function IncidentCard({ incident, onClick, showActions = false, role }: IncidentCardProps) {
  return (
    <div
      onClick={() => onClick?.(incident.id)}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => { if (e.key === "Enter") onClick?.(incident.id) }}
      className="cursor-pointer"
    >
      <Card className="hover:shadow-operational transition-shadow">
      <CardHeader className="pb-3">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-2">
          <CardTitle className="text-base leading-snug">{incident.title}</CardTitle>
          <Badge variant="danger" className={statusColor(incident.status)}>
            {incident.status}
          </Badge>
        </div>
      </CardHeader>
      <CardContent className="pb-3">
        <p className="text-sm text-charcoal-600 line-clamp-2">{incident.description ?? "No description provided."}</p>
        <div className="mt-3 flex flex-wrap gap-2 text-xs">
          <Badge variant="teal">{incident.category}</Badge>
          <Badge variant="warning">{incident.severity}</Badge>
          <Badge variant="default">{formatRelative(incident.created_at)}</Badge>
          {incident.verification_status === "verified" && (
            <Badge variant="success">&#10003; Verified</Badge>
          )}
        </div>
        {incident.address && (
          <p className="mt-2 text-xs text-charcoal-500">{incident.address}</p>
        )}
      </CardContent>
      {showActions && role && (
        <CardFooter>
          <div className="flex items-center gap-2">
            <Link to={`/command/incidents/${incident.id}`}>
              <Button variant="outline" size="sm">Review</Button>
            </Link>
            {role === "DISPATCHER" && incident.verification_status !== "verified" && (
              <Button
                variant="destructive"
                size="sm"
                onClick={(e) => {
                  e.stopPropagation()
                  onClick?.(incident.id)
                }}
              >
                Verify
              </Button>
            )}
          </div>
        </CardFooter>
      )}
      </Card>
    </div>
  )
}
