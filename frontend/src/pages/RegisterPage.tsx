import { useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Alert } from "@/components/ui/states"
import { useAuth } from "@/contexts/AuthContext"
import type { RegisterInput } from "@/types"

export function RegisterPage() {
  const [form, setForm] = useState<RegisterInput>({
    email: "",
    password: "",
    full_name: "",
    phone: "",
    role: "CITIZEN",
  })
  const [error, setError] = useState("")
  const [submitting, setSubmitting] = useState(false)
  const [registered, setRegistered] = useState(false)
  const { register, login } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError("")
    setSubmitting(true)
    try {
      await register(form)
      // Auto-login after registration
      await login(form.email, form.password)
      setRegistered(true)
      navigate("/", { replace: true })
    } catch (err: any) {
      setError(err?.message || "Registration failed. Please try again.")
    } finally {
      setSubmitting(false)
    }
  }

  if (registered) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-navy-50 px-6">
        <Card className="w-full max-w-md">
          <CardHeader>
            <CardTitle className="text-2xl">Account created</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-charcoal-600">
              Welcome, {form.full_name || form.email}. You have been signed in.
            </p>
            <Button
              onClick={() => navigate("/")}
              className="w-full mt-4"
            >
              Continue
            </Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-navy-50 px-6">
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle className="text-2xl">Create account</CardTitle>
        </CardHeader>
        <CardContent>
          {error && <Alert variant="error">{error}</Alert>}
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input label="Full name" placeholder="Full name" required
              value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
            <Input label="Email" type="email" placeholder="name@example.com" required
              value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
            <Input label="Phone" placeholder="+91 99999 00000"
              value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
            <Input label="Password" type="password" placeholder="••••••••" required
              value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
            <div className="space-y-2">
              <label className="block text-sm font-medium text-charcoal-700">Role</label>
              <select
                value={form.role}
                onChange={(e) => setForm({ ...form, role: e.target.value as any })}
                className="block w-full rounded-md border border-charcoal-200 bg-charcoal-50 text-charcoal-900 focus:ring-2 focus:ring-resq-600 outline-none"
              >
                <option value="CITIZEN">Citizen</option>
                <option value="DISPATCHER">Dispatcher</option>
                <option value="RESPONDER">Responder</option>
              </select>
            </div>
            <Button type="submit" variant="default" className="w-full" disabled={submitting}>
              {submitting ? "Creating account..." : "Create account"}
            </Button>
          </form>
          <p className="mt-6 text-center text-sm text-charcoal-500">
            Already have an account?{" "}
            <Link to="/login" className="text-resq-600 hover:underline font-medium">
              Sign in
            </Link>
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
