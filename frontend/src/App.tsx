import { BrowserRouter, Routes, Route, Navigate, Outlet } from "react-router-dom"
import { AuthProvider } from "@/contexts/AuthContext"
import { ProtectedRoute } from "@/components/layout/ProtectedRoute"
import AppLayout from "@/components/layout/AppLayout"

import { HomePage } from "@/pages/HomePage"
import { LoginPage } from "@/pages/LoginPage"
import { RegisterPage } from "@/pages/RegisterPage"
import { CitizenHomePage } from "@/pages/CitizenHomePage"
import { CitizenReportPage } from "@/pages/CitizenReportPage"
import { CitizenIncidentsPage } from "@/pages/CitizenIncidentsPage"
import { IncidentDetailPage } from "@/pages/IncidentDetailPage"
import { CommandDashboardPage } from "@/pages/CommandDashboardPage"
import { CommandIncidentsPage } from "@/pages/CommandIncidentsPage"
import { CommandMapPage } from "@/pages/CommandMapPage"
import { CommandResourcesPage } from "@/pages/CommandResourcesPage"
import { CommandRespondersPage } from "@/pages/CommandRespondersPage"
import { CommandAssignmentsPage } from "@/pages/CommandAssignmentsPage"
import { ResponderDashboardPage } from "@/pages/ResponderDashboardPage"
import { ResponderTasksPage } from "@/pages/ResponderTasksPage"

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route element={<AppLayout />}>
            <Route path="citizen" element={<ProtectedRoute roles={["CITIZEN"]}><Outlet /></ProtectedRoute>}>
              <Route index element={<CitizenHomePage />} />
              <Route path="report" element={<CitizenReportPage />} />
              <Route path="incidents" element={<CitizenIncidentsPage />} />
              <Route path="incidents/:id" element={<IncidentDetailPage />} />
            </Route>

            <Route path="command" element={<ProtectedRoute roles={["DISPATCHER"]}><Outlet /></ProtectedRoute>}>
              <Route index element={<CommandDashboardPage />} />
              <Route path="incidents" element={<CommandIncidentsPage />} />
              <Route path="incidents/:id" element={<IncidentDetailPage />} />
              <Route path="map" element={<CommandMapPage />} />
              <Route path="resources" element={<CommandResourcesPage />} />
              <Route path="responders" element={<CommandRespondersPage />} />
              <Route path="assignments" element={<CommandAssignmentsPage />} />
            </Route>

            <Route path="responder" element={<ProtectedRoute roles={["RESPONDER"]}><Outlet /></ProtectedRoute>}>
              <Route index element={<ResponderDashboardPage />} />
              <Route path="tasks" element={<ResponderTasksPage />} />
              <Route path="map" element={<CommandMapPage />} />
            </Route>

            <Route path="unauthorized" element={
              <div className="p-12 text-center">
                <h2 className="text-xl font-bold text-charcoal-900">Not authorized</h2>
                <p className="text-charcoal-600">Your role does not have access to this page.</p>
                <button className="mt-4 text-resq-600 hover:underline" onClick={() => { window.location.href = "/" }}>Return home</button>
              </div>
            } />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
