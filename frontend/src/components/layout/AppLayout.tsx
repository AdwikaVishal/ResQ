import { useState } from "react"
import { Outlet, useLocation } from "react-router-dom"
import { useAuth } from "@/contexts/AuthContext"
import { Navbar } from "@/components/layout/Sidebar"
import { Spinner } from "@/components/ui/loader"
import { AgentProvider } from "@/features/agent/AgentProvider"
import { AgentLauncher } from "@/features/agent/AgentLauncher"
import { AgentPanel } from "@/features/agent/AgentPanel"

export default function AppLayout() {
  const { user, isLoading } = useAuth()
  const location = useLocation()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  if (isLoading) return <Spinner />

  return (
    <AgentProvider>
      <div className="flex h-screen flex-col bg-navy-50">
        <Navbar />
        <div className="flex flex-1 overflow-hidden">
          <aside
            className={`fixed inset-y-0 left-0 z-30 w-64 border-r border-charcoal-200 bg-navy-900 text-charcoal-100 transform transition-transform duration-300 ${
              sidebarOpen ? "translate-x-0" : "-translate-x-full"
            } md:relative md:translate-x-0`}
          >
            <div className="flex items-center justify-between px-6 py-6 border-b border-charcoal-800">
              <span className="text-resq-600 font-bold">R</span>
              <span className="font-semibold text-lg tracking-tight">RESQ</span>
              <button
                onClick={() => setSidebarOpen(false)}
                className="rounded-md p-2 text-charcoal-300 hover:bg-charcoal-800 hover:text-white"
                aria-label="Close navigation"
              >
                &#10006;
              </button>
            </div>
            <nav className="flex-1 px-4 space-y-1 overflow-y-auto">
              {navLinks(user?.role).map((link) => (
                <a
                  key={link.path}
                  href={link.path}
                  className={`block flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                    location.pathname === link.path
                      ? "bg-resq-600/10 text-resq-100 border-r-3 border-resq-600"
                      : "text-charcoal-300 hover:bg-charcoal-800 hover:text-white"
                  }`}
                  onClick={() => setSidebarOpen(false)}
                >
                  {link.label}
                </a>
              ))}
            </nav>
            <div className="px-6 py-6 border-t border-charcoal-800">
              <p className="text-xs text-charcoal-400 mb-2">Role</p>
              <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold uppercase ${roleColor(user?.role ?? "CITIZEN")}`}>
                {roleLabel(user?.role ?? "CITIZEN")}
              </span>
              {user && <p className="mt-1 text-xs text-charcoal-400 truncate">{user.email}</p>}
            </div>
          </aside>
          {sidebarOpen && (
            <div
              className="fixed inset-0 z-20 bg-charcoal-900/40 backdrop-blur-sm md:hidden"
              onClick={() => setSidebarOpen(false)}
              aria-hidden="true"
            />
          )}
          <main className="flex-1 overflow-y-auto bg-navy-50">
            <Outlet context={{ role: user?.role }} />
          </main>
        </div>
        <AgentLauncher />
        <AgentPanel />
      </div>
    </AgentProvider>
  )
}

function navLinks(role: string | undefined) {
  const links: Record<string, { label: string; path: string }[]> = {
    CITIZEN: [
      { label: "Home", path: "/citizen" },
      { label: "Report Incident", path: "/citizen/report" },
      { label: "My Incidents", path: "/citizen/incidents" },
    ],
    DISPATCHER: [
      { label: "Command Center", path: "/command" },
      { label: "Incidents", path: "/command/incidents" },
      { label: "Map", path: "/command/map" },
      { label: "Resources", path: "/command/resources" },
      { label: "Responders", path: "/command/responders" },
      { label: "Assignments", path: "/command/assignments" },
    ],
    RESPONDER: [
      { label: "Dashboard", path: "/responder" },
      { label: "Tasks", path: "/responder/tasks" },
      { label: "Map", path: "/command/map" },
    ],
  }
  return role ? (links[role] ?? []) : []
}

function roleLabel(role: string) {
  return { CITIZEN: "Citizen", DISPATCHER: "Dispatcher", RESPONDER: "Responder" }[role] ?? role
}

function roleColor(role: string) {
  return {
    CITIZEN: "bg-teal-50 text-teal-900 border border-teal-200",
    DISPATCHER: "bg-danger-50 text-danger-900 border border-danger-200",
    RESPONDER: "bg-amber-50 text-amber-900 border border-amber-200",
  }[role] ?? "bg-teal-50 text-teal-900 border border-teal-200"
}
