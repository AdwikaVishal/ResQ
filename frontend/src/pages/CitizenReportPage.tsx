import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from "@/components/ui/card"
import { Alert } from "@/components/ui/states"
import { Badge } from "@/components/ui/badge"
import { api } from "@/services/api"
import type { IncidentCreateInput, GeoJSONPoint } from "@/types"
import { INCIDENT_CATEGORIES, INCIDENT_SEVERITIES, severityColor } from "@/lib/incidents"

type Step = 1 | 2 | 3 | 4 | 5 | 6

interface FormData {
  title: string
  description: string
  category: string
  severity: string
  location: GeoJSONPoint | null
  address: string
  reported_urgency: string
}

const INITIAL: FormData = {
  title: "",
  description: "",
  category: "",
  severity: "",
  location: null,
  address: "",
  reported_urgency: "",
}

export function CitizenReportPage() {
  const navigate = useNavigate()
  const [step, setStep] = useState<Step>(1)
  const [form, setForm] = useState<FormData>(INITIAL)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState<{ id: string; status: string; title: string } | null>(null)
  const [triage, setTriage] = useState<{ suggested_severity: string; missing_information: string[] } | null>(null)

  const setField = <K extends keyof FormData>(key: K, value: FormData[K]) => {
    setForm((prev) => ({ ...prev, [key]: value }))
    setErrors((prev) => { const next = { ...prev }; delete next[key]; return next })
  }

  const validateStep = (s: Step): boolean => {
    const next: Record<string, string> = {}
    if (s === 1) {
      if (!form.title.trim()) next.title = "A short title is required."
      if (!form.category) next.category = "Please select an incident type."
    } else if (s === 2) {
      if (!form.description.trim() || form.description.trim().length < 10) {
        next.description = "Please describe what happened (at least 10 characters)."
      }
    } else if (s === 3) {
      if (!form.location) next.location = "Please enter or select a location."
      if (!form.address.trim()) next.address = "Please provide an address or location description."
    } else if (s === 4) {
      if (!form.reported_urgency) next.reported_urgency = "Please indicate how urgent this is."
    }
    setErrors(next)
    return Object.keys(next).length === 0
  }

  const goNext = () => {
    if (!validateStep(step)) return
    if (step === 6) return
    setStep((s) => s + 1 as Step)
    if (step === 4) runTriage()
  }

  const goPrev = () => setStep((s) => s - 1 as Step)

  const runTriage = async () => {
    try {
      const res = await api.triage({
        category: form.category,
        description: form.description,
        has_location: !!form.location,
        reported_urgency: form.reported_urgency,
        corroboration_count: 1,
      })
      setTriage({
        suggested_severity: res.suggested_severity,
        missing_information: res.missing_information,
      })
      if (!form.severity) setField("severity", res.suggested_severity)
    } catch {
      // triage is advisory; don't block reporting
    }
  }

  const useMyLocation = () => {
    if (!navigator.geolocation) return
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const { latitude, longitude } = pos.coords
        setField("location", { type: "Point", coordinates: [longitude, latitude] })
      },
      () => alert("Unable to retrieve your location. Please enter it manually."),
      { enableHighAccuracy: true, timeout: 10000 },
    )
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!validateStep(6)) return
    setSubmitting(true)
    try {
      const payload: IncidentCreateInput = {
        title: form.title.trim(),
        description: form.description.trim(),
        category: form.category as any,
        severity: form.severity as any,
        location: form.location!,
        address: form.address.trim() || undefined,
        source: "web",
      }
      const incident = await api.createIncident(payload)
      setResult({ id: incident.id, status: incident.status, title: incident.title })
      setStep(6 as Step)
    } catch (err: any) {
      setErrors({ submit: err?.message || "Failed to submit report. Please try again." })
    } finally {
      setSubmitting(false)
    }
  }

  const progress = (step - 1) / 5

  return (
    <div className="max-w-2xl mx-auto py-6 sm:py-10 px-4">
      <a href="/citizen" className="inline-flex items-center gap-2 text-sm text-resq-600 hover:underline mb-6">
        &#8592; Back to home
      </a>

      {step === 6 ? (
        <Card>
          <CardHeader>
            <CardTitle className="text-2xl">Report submitted</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-3 p-4 rounded-xl bg-teal-50 border border-teal-200">
              <span className="text-2xl">&#10003;</span>
              <div>
                <div className="font-semibold text-charcoal-900">{result?.title}</div>
                <div className="text-xs text-teal-900">Incident reference: {result?.id}</div>
                <div className="text-xs text-teal-900">Status: {result?.status}</div>
              </div>
            </div>
            <Alert variant="info">
              Your report has been received and recorded as <strong>{result?.status}</strong>. A dispatcher will
              review and verify it. This does not mean a rescue team has been dispatched.
            </Alert>
            <p className="text-sm text-charcoal-600">
              For a life-threatening emergency, please contact official emergency services immediately.
            </p>
            <div className="space-y-3">
              <a href={`/citizen/incidents/${result?.id}`} className="block">
                <Button variant="default" className="w-full">View incident details</Button>
              </a>
              <Button variant="outline" className="w-full" onClick={() => navigate("/citizen")}>
                Return to home
              </Button>
            </div>
          </CardContent>
        </Card>
      ) : (
        <>
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-xl font-bold text-charcoal-900">Report an emergency</h2>
            <span className="text-xs font-medium text-charcoal-500 uppercase tracking-wider">Step {step} of 5</span>
          </div>
          <div className="w-full bg-charcoal-200 rounded-full h-2 mb-6 overflow-hidden">
            <div className="h-full bg-resq-600 transition-all duration-300" style={{ width: `${progress * 100}%` }} />
          </div>

          <Card>
            {step === 1 && (
              <>
                <CardHeader>
                  <CardTitle>What type of incident is this?</CardTitle>
                  <p className="text-sm text-charcoal-600">Select the category that best matches the emergency.</p>
                </CardHeader>
                <CardContent className="pt-0">
                  {errors.title && <p className="mb-3 text-xs text-danger-600">{errors.title}</p>}
                  <div className="grid md:grid-cols-2 gap-3">
                    {INCIDENT_CATEGORIES.map((c) => (
                      <Button
                        key={c.value}
                        variant="outline"
                        size="lg"
                        className={`w-full justify-start text-left ${form.category === c.value ? "bg-resq-600/10 border-resq-600 text-resq-600" : "text-charcoal-700 hover:bg-charcoal-100"}`}
                        onClick={() => { setField("category", c.value); if (!form.title) setField("title", `${c.label} incident`) }}
                      >
                        {c.label}
                      </Button>
                    ))}
                  </div>
                  {errors.category && <p className="mt-2 text-xs text-danger-600">{errors.category}</p>}
                </CardContent>
              </>
            )}
            {step === 2 && (
              <>
                <CardHeader>
                  <CardTitle>Describe what happened</CardTitle>
                  <p className="text-sm text-charcoal-600">Include as much detail as you can safely provide.</p>
                </CardHeader>
                <CardContent className="pt-0">
                  {errors.description && <p className="mb-3 text-xs text-danger-600">{errors.description}</p>}
                  <textarea
                    className="block w-full rounded-md border border-charcoal-200 bg-charcoal-50 text-charcoal-900 focus:ring-2 focus:ring-resq-600 outline-none min-h-[140px]"
                    placeholder="e.g. Waterlogging on MG Road; vehicles stranded..."
                    value={form.description}
                    onChange={(e) => setField("description", e.target.value)}
                  />
                </CardContent>
              </>
            )}
            {step === 3 && (
              <>
                <CardHeader>
                  <CardTitle>Where is it happening?</CardTitle>
                  <p className="text-sm text-charcoal-600">Enter the location so responders can find it.</p>
                </CardHeader>
                <CardContent className="pt-0">
                  {errors.location && <p className="mb-3 text-xs text-danger-600">{errors.location}</p>}
                  {errors.address && <p className="mb-3 text-xs text-danger-600">{errors.address}</p>}
                  <div className="space-y-3">
                    <div className="flex items-center gap-2">
                      <Button variant="outline" size="sm" onClick={useMyLocation}>
                        &#128197; Use my current location
                      </Button>
                      <span className="text-xs text-charcoal-500">(browser geolocation)</span>
                    </div>
                    <div className="grid md:grid-cols-2 gap-3">
                      <Input label="Latitude" type="number" step="any"
                        value={form.location ? String(form.location.coordinates[1]) : ""}
                        onChange={(e) => {
                          const v = parseFloat(e.target.value)
                          if (form.location && !isNaN(v)) setField("location", { type: "Point", coordinates: [form.location.coordinates[0], v] })
                          else if (!isNaN(v)) setField("location", { type: "Point", coordinates: [0, v] })
                        }}
                      />
                      <Input label="Longitude" type="number" step="any"
                        value={form.location ? String(form.location.coordinates[0]) : ""}
                        onChange={(e) => {
                          const v = parseFloat(e.target.value)
                          if (form.location && !isNaN(v)) setField("location", { type: "Point", coordinates: [v, form.location.coordinates[1]] })
                          else if (!isNaN(v)) setField("location", { type: "Point", coordinates: [v, 0] })
                        }}
                      />
                    </div>
                    <Input label="Address / location description" placeholder="e.g. MG Road, Bengaluru"
                      value={form.address} onChange={(e) => setField("address", e.target.value)} />
                  </div>
                  <p className="mt-2 text-xs text-charcoal-500">
                    Longitude first, then latitude (GeoJSON convention).
                  </p>
                </CardContent>
              </>
            )}
            {step === 4 && (
              <>
                <CardHeader>
                  <CardTitle>How urgent is this?</CardTitle>
                  <p className="text-sm text-charcoal-600">Your urgency helps the dispatcher prioritize.</p>
                </CardHeader>
                <CardContent className="pt-0">
                  {errors.reported_urgency && <p className="mb-3 text-xs text-danger-600">{errors.reported_urgency}</p>}
                  <div className="grid md:grid-cols-2 gap-3">
                    {INCIDENT_SEVERITIES.map((s) => (
                      <Button
                        key={s.value}
                        variant="outline"
                        size="lg"
                        className={`w-full justify-start text-left ${form.reported_urgency === s.value ? "bg-amber-50/50 border-amber-300 text-amber-900" : "text-charcoal-700 hover:bg-charcoal-100"}`}
                        onClick={() => setField("reported_urgency", s.value)}
                      >
                        {s.label}
                      </Button>
                    ))}
                  </div>
                  {triage && (
                    <div className="mt-4 p-3 rounded-lg border border-resq-200 bg-resq-50">
                      <div className="text-xs font-medium text-resq-900 mb-1">Triage suggestion (advisory)</div>
                      <div className="text-sm text-resq-900">Suggested severity: <span className="font-semibold">{triage.suggested_severity}</span></div>
                      {triage.missing_information.length > 0 && (
                        <div className="mt-2 text-xs text-resq-700">
                          <span className="font-semibold">Missing: </span>{triage.missing_information.join("; ")}
                        </div>
                      )}
                    </div>
                  )}
                </CardContent>
              </>
            )}
            {step === 5 && (
              <>
                <CardHeader>
                  <CardTitle>Review your report</CardTitle>
                  <p className="text-sm text-charcoal-600">Confirm the details before submitting.</p>
                </CardHeader>
                <CardContent className="pt-0 space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-xs font-medium text-charcoal-500">Title</div>
                      <div className="text-sm text-charcoal-900">{form.title}</div>
                    </div>
                    <div>
                      <div className="text-xs font-medium text-charcoal-500">Category</div>
                      <div className="text-sm text-charcoal-900 capitalize">{INCIDENT_CATEGORIES.find((c) => c.value === form.category)?.label}</div>
                    </div>
                    <div>
                      <div className="text-xs font-medium text-charcoal-500">Severity</div>
                      <Badge variant="danger" className={severityColor(form.severity)}>{form.severity}</Badge>
                    </div>
                    <div>
                      <div className="text-xs font-medium text-charcoal-500">Urgency</div>
                      <div className="text-sm text-charcoal-900 capitalize">{form.reported_urgency}</div>
                    </div>
                    <div>
                      <div className="text-xs font-medium text-charcoal-500">Address</div>
                      <div className="text-sm text-charcoal-900">{form.address || "Not provided"}</div>
                    </div>
                    <div>
                      <div className="text-xs font-medium text-charcoal-500">Location</div>
                      <div className="text-sm text-charcoal-900">
                        {form.location ? `${form.location.coordinates[1].toFixed(5)}, ${form.location.coordinates[0].toFixed(5)}` : "Not set"}
                      </div>
                    </div>
                  </div>
                  <div className="pt-2 border-t border-charcoal-200">
                    <div className="text-xs font-medium text-charcoal-500">Description</div>
                    <div className="text-sm text-charcoal-900 leading-relaxed">{form.description}</div>
                  </div>
                  <Alert variant="info">
                    Submitting creates an incident record. Dispatchers will review it; this is not a dispatch confirmation.
                  </Alert>
                </CardContent>
              </>
            )}
            <CardFooter className="pt-6">
              <div className="flex items-center justify-between">
                {step > 1 && (
                  <Button variant="outline" onClick={goPrev} disabled={submitting}>Back</Button>
                )}
                <Button variant="default" onClick={step === 5 ? handleSubmit : goNext} disabled={submitting}>
                  {submitting ? "Submitting..." : step === 5 ? "Submit report" : "Next"}
                </Button>
              </div>
            </CardFooter>
          </Card>
        </>
      )}
    </div>
  )
}
