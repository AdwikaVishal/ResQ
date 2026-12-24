interface BadgeProps {
  variant?: "default" | "success" | "warning" | "danger" | "teal" | "outline"
  className?: string
  children: React.ReactNode
}

const variants: Record<string, string> = {
  default: "bg-charcoal-100 text-charcoal-900 border border-charcoal-200",
  success: "bg-teal-50 text-resq-900 border border-resq-100",
  warning: "bg-amber-50 text-amber-900 border border-amber-200",
  danger: "bg-danger-50 text-danger-900 border border-danger-200",
  teal: "bg-resq-50 text-resq-900 border border-resq-200",
  outline: "bg-transparent text-charcoal-700 border border-charcoal-200",
}

export function Badge({ variant = "default", className, children }: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold uppercase tracking-tighter ${variants[variant]} ${className ?? ""}`}
    >
      {children}
    </span>
  )
}
