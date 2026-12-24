interface EmptyStateProps {
  title: string
  description?: string
  action?: React.ReactNode
  className?: string
}

export function EmptyState({ title, description, action, className }: EmptyStateProps) {
  return (
    <div className={`flex flex-col items-center justify-center text-center p-12 ${className ?? ""}`}>
      <div className="mb-4 opacity-40">&#128680;</div>
      <h3 className="text-lg font-semibold text-charcoal-900">{title}</h3>
      {description && (
        <p className="mt-2 text-sm text-charcoal-600 max-w-[400px]">{description}</p>
      )}
      {action && <div className="mt-6">{action}</div>}
    </div>
  )
}

interface ErrorStateProps {
  title: string
  description?: string
  onRetry?: () => void
  retryLabel?: string
  className?: string
}

export function ErrorState({
  title,
  description,
  onRetry,
  retryLabel = "Retry",
  className,
}: ErrorStateProps) {
  return (
    <div className={`flex flex-col items-center justify-center text-center p-12 ${className ?? ""}`}>
      <div className="mb-4 text-danger-600">&#128682;</div>
      <h3 className="text-lg font-semibold text-charcoal-900">{title}</h3>
      {description && (
        <p className="mt-2 text-sm text-charcoal-600 max-w-[400px]">{description}</p>
      )}
      {onRetry && (
        <button
          onClick={onRetry}
          className="mt-6 inline-flex items-center rounded-md border border-resq-600 bg-resq-600 px-4 py-2 text-sm font-medium text-white hover:bg-resq-500 focus:outline-none focus:ring-2 focus:ring-resq-600 disabled:opacity-60"
        >
          {retryLabel}
        </button>
      )}
    </div>
  )
}

interface AlertProps {
  variant?: "info" | "success" | "warning" | "error"
  children: React.ReactNode
  className?: string
}

export function Alert({ variant = "info", children, className }: AlertProps) {
  const styles: Record<string, string> = {
    info: "bg-resq-50 border border-resq-200 text-resq-900",
    success: "bg-teal-50 border border-teal-200 text-teal-900",
    warning: "bg-amber-50 border border-amber-200 text-amber-900",
    error: "bg-danger-50 border border-danger-200 text-danger-900",
  }
  return (
    <div
      role="alert"
      className={`rounded-lg border p-4 text-sm ${styles[variant]} ${className ?? ""}`}
    >
      {children}
    </div>
  )
}
