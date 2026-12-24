import { Link, useLocation } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

const FEATURES = [
  {
    title: "Report emergencies",
    description: "Citizens file incident reports with location, category, and urgency.",
  },
  {
    title: "Command center",
    description: "Dispatchers monitor, verify, and coordinate incidents on a live map.",
  },
  {
    title: "Responder tasks",
    description: "Responders view assignments, inspect incidents, and update progress.",
  },
  {
    title: "Resource registry",
    description: "Track available resources and run proximity searches near incidents.",
  },
]

export function HomePage() {
  const location = useLocation()
  const authenticated = location.state?.authenticated
  return (
    <div className="min-h-screen flex flex-col bg-navy-900 text-charcoal-100">
      <header className="border-b border-charcoal-800 bg-navy-950/80 backdrop-blur sticky top-0 z-10">
        <div className="flex items-center justify-between px-6 py-4">
          <span className="text-resq-500 font-bold text-lg">R</span>
          <span className="ml-1 font-bold text-xl tracking-tight">RESQ</span>
          <div className="flex items-center gap-3">
            <Link to="/login" className="text-sm text-charcoal-300 hover:text-white">Sign in</Link>
            <Button variant="outline">Get started</Button>
          </div>
        </div>
      </header>

      <section className="flex-1 flex flex-col items-center justify-center px-6 py-12">
        <h1 className="text-4xl md:text-6xl font-bold tracking-tight text-center text-charcoal-100">
          Respond faster. Coordinate smarter. Save lives.
        </h1>
        <p className="mt-4 max-w-2xl text-center text-charcoal-400 text-lg">
          RESQ is a voice-first disaster-response and coordination platform. Report
          incidents, view the operational map, and manage assignments in real time.
        </p>
        <div className="mt-10 flex flex-col sm:flex-row gap-4 justify-center">
          <Button size="lg" className="w-full sm:w-auto">
            Report an incident
          </Button>
          <Link to="/login" className="block">
            <Button variant="outline" size="lg" className="w-full sm:w-auto">
              Enter command center
            </Button>
          </Link>
        </div>
        {authenticated && (
          <p className="mt-6 text-xs text-charcoal-500">Signed in — use the top navigation to enter your role workspace.</p>
        )}
      </section>

      <section className="border-t border-charcoal-800 py-16 px-6">
        <h2 className="text-xl font-semibold text-center text-charcoal-200 mb-10">Capabilities</h2>
        <ul className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 max-w-6xl mx-auto">
          {FEATURES.map((f) => (
            <li key={f.title}>
              <Card padding="md">
                <CardHeader className="pb-3">
                  <CardTitle className="text-base">{f.title}</CardTitle>
                </CardHeader>
                <CardContent className="pb-0">
                  <p className="text-sm text-charcoal-400 leading-relaxed">{f.description}</p>
                </CardContent>
              </Card>
            </li>
          ))}
        </ul>
      </section>

      <footer className="border-t border-charcoal-800 py-8 px-6 text-center">
        <p className="text-xs text-charcoal-500">
          RESQ — synthetic demonstration data around Bengaluru. Not a substitute for
          official emergency services. In a real emergency, call your local emergency number.
        </p>
      </footer>
    </div>
  )
}
