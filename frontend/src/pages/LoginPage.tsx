import { useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Alert } from "@/components/ui/states"
import { useAuth } from "@/contexts/AuthContext"

export function LoginPage() {
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState("")
  const [submitting, setSubmitting] = useState(false)
  const { login } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError("")
    setSubmitting(true)
    try {
      await login(email, password)
      navigate("/", { replace: true })
    } catch (err: any) {
      setError(err?.message || "Login failed. Please try again.")
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-navy-50 px-6">
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle className="text-2xl">Sign in</CardTitle>
        </CardHeader>
        <CardContent>
          {error && <Alert variant="error">{error}</Alert>}
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input label="Email" type="email" placeholder="name@example.com" required
              value={email} onChange={(e) => setEmail(e.target.value)} />
            <Input label="Password" type="password" required
              value={password} onChange={(e) => setPassword(e.target.value)} />
            <Button type="submit" variant="default" className="w-full" disabled={submitting}>
              {submitting ? "Signing in..." : "Sign in"}
            </Button>
          </form>
          <p className="mt-6 text-center text-sm text-charcoal-500">
            Don&rsquo;t have an account?{" "}
            <Link to="/register" className="text-resq-600 hover:underline font-medium">
              Create one
            </Link>
          </p>
          <p className="mt-2 text-center text-xs text-charcoal-400">
            Demo credentials are pre-seeded. Never hardcode credentials in production.
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
