export function Loader({ className }: { className?: string } = {}) {
  return (
    <div
      className={`inline-block h-8 w-8 animate-spin rounded-full border-4 border-charcoal-200 border-t-resq-600 ${className ?? ""}`}
      role="status"
      aria-label="Loading"
    >
      <span className="sr-only">Loading...</span>
    </div>
  )
}

export function Spinner({ className }: { className?: string } = {}) {
  return (
    <div className={`flex items-center justify-center min-h-[200px] ${className ?? ""}`}>
      <Loader />
    </div>
  )
}
