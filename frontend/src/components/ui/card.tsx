interface CardProps {
  children: React.ReactNode
  className?: string
  padding?: "none" | "sm" | "md" | "lg"
}

export function Card({ children, className, padding = "md" }: CardProps) {
  const pad = { none: "", sm: "p-4", md: "p-6", lg: "p-8" }[padding]
  return (
    <div
      className={`rounded-xl border border-charcoal-200 bg-charcoal-50 shadow-sm ${pad} ${className ?? ""}`}
    >
      {children}
    </div>
  )
}

interface CardHeaderProps {
  children: React.ReactNode
  className?: string
}

export function CardHeader({ children, className }: CardHeaderProps) {
  return (
    <div className={`flex flex-col space-y-1.5 pb-6 ${className ?? ""}`}>{children}</div>
  )
}

interface CardTitleProps {
  children: React.ReactNode
  className?: string
}

export function CardTitle({ children, className }: CardTitleProps) {
  return (
    <h3 className={`text-lg font-semibold leading-none tracking-tight text-charcoal-900 ${className ?? ""}`}>
      {children}
    </h3>
  )
}

interface CardContentProps {
  children: React.ReactNode
  className?: string
}

export function CardContent({ children, className }: CardContentProps) {
  return (
    <div className={`pb-6 ${className ?? ""}`}>{children}</div>
  )
}

interface CardFooterProps {
  children: React.ReactNode
  className?: string
}

export function CardFooter({ children, className }: CardFooterProps) {
  return (
    <div className={`flex items-center pt-6 ${className ?? ""}`}>{children}</div>
  )
}
