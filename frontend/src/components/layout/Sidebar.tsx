import { NavLink, useLocation, useNavigate } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { useAuth } from "@/contexts/AuthContext"

export const NAV_LINKS: Record<string, { label: string; path: string; roles: string[] }[]> = {
  CITIZEN: [
    { label: "Home", path: "/citizen", roles: ["CITIZEN"] },
    { label: "Report Incident", path: "/citizen/report", roles: ["CITIZEN"] },
    { label: "My Incidents", path: "/citizen/incidents", roles: ["CITIZEN"] },
  ],
  DISPATCHER: [
    { label: "Command Center", path: "/command", roles: ["DISPATCHER"] },
    { label: "Incidents", path: "/command/incidents", roles: ["DISPATCHER"] },
    { label: "Map", path: "/command/map", roles: ["DISPATCHER", "RESPONDER"] },
    { label: "Resources", path: "/command/resources", roles: ["DISPATCHER"] },
    { label: "Responders", path: "/command/responders", roles: ["DISPATCHER"] },
    { label: "Assignments", path: "/command/assignments", roles: ["DISPATCHER"] },
  ],
  RESPONDER: [
    { label: "Dashboard", path: "/responder", roles: ["RESPONDER"] },
    { label: "Tasks", path: "/responder/tasks", roles: ["RESPONDER"] },
    { label: "Map", path: "/command/map", roles: ["DISPATCHER", "RESPONDER"] },
  ],
}

const ROLE_LABELS: Record<string, string> = {
  CITIZEN: "Citizen",
  DISPATCHER: "Dispatcher",
  RESPONDER: "Responder",
}

export function Sidebar() {
  const { user } = useAuth()
  const links = user ? (NAV_LINKS[user.role] ?? []) : []
  return (
    <aside className="hidden md:flex flex-col w-64 border-r border-charcoal-200 bg-navy-900 text-charcoal-100">
      <div className="flex items-center gap-2 px-6 py-6 border-b border-charcoal-800">
        <span className="text-resq-600 font-bold">R</span>
        <span className="font-semibold text-lg tracking-tight">RESQ</span>
      </div>
      <nav className="flex-1 px-4 space-y-1">
        {links.map((link) => (
          <NavLink
            key={link.path}
            to={link.path}
            end={link.path === "/"}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                isActive
                  ? "bg-resq-600/10 text-resq-100 border-r-3 border-resq-600"
                  : "text-charcoal-300 hover:bg-charcoal-800 hover:text-white"
              }`
            }
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
      <div className="px-6 py-6 border-t border-charcoal-800">
        <p className="text-xs text-charcoal-400 mb-2">Role</p>
        <BadgeRole role={user?.role ?? "CITIZEN"} />
        {user && (
          <p className="mt-1 text-xs text-charcoal-400 truncate">{user.email}</p>
        )}
      </div>
    </aside>
  )
}

function BadgeRole({ role }: { role: string }) {
  const color: Record<string, string> = {
    CITIZEN: "bg-teal-50 text-teal-900 border border-teal-200",
    DISPATCHER: "bg-danger-50 text-danger-900 border border-danger-200",
    RESPONDER: "bg-amber-50 text-amber-900 border border-amber-200",
  }
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold uppercase ${color[role] ?? color.CITIZEN}`}>
      {ROLE_LABELS[role] ?? role}
    </span>
  )
}

export function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  return (
    <header className="sticky top-0 z-20 border-b border-charcoal-200 bg-charcoal-50/80 backdrop-blur">
      <div className="flex items-center justify-between px-6 py-3">
        <div className="flex items-center gap-3">
          <Button variant="ghost" size="icon" onClick={() => document.dispatchEvent(new Event("toggle-sidebar"))}>
            <span className="sr-only">Toggle navigation</span>
            &#9776;
          </Button>
          <span className="font-bold text-charcoal-900 tracking-tight">RESQ</span>
        </div>
        <div className="flex items-center gap-3">
          <span className="hidden sm:block text-sm text-charcoal-600">
            {location.pathname.replace(/^\//, "") || "Home"}
          </span>
          {user ? (
            <div className="flex items-center gap-2">
              <span className="hidden sm:inline text-sm font-medium text-charcoal-900">{user.full_name ?? user.email}</span>
              <BadgeRole role={user.role} />
              <Button
                variant="outline"
                size="sm"
                onClick={() => { logout().then(() => navigate("/login")) }}
              >
                Sign out
              </Button>
            </div>
          ) : (
            <Button variant="default" onClick={() => navigate("/login")}>Sign in</Button>
          )}
        </div>
      </div>
    </header>
  )
}
