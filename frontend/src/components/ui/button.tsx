import { type ComponentPropsWithRef, forwardRef } from "react"

interface ButtonProps extends ComponentPropsWithRef<"button"> {
  variant?: "default" | "destructive" | "outline" | "ghost" | "secondary"
  size?: "default" | "sm" | "lg" | "icon"
}

const base =
  "inline-flex items-center justify-center rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-resq-600 disabled:pointer-events-none disabled:opacity-50"

const variants: Record<string, string> = {
  default: "bg-resq-600 text-white hover:bg-resq-500",
  destructive: "bg-danger-600 text-white hover:bg-danger-500",
  outline: "border border-charcoal-200 bg-charcoal-100 hover:bg-charcoal-200 text-charcoal-900",
  ghost: "hover:bg-charcoal-200 text-charcoal-900",
  secondary: "bg-charcoal-800 text-white hover:bg-charcoal-700",
}

const sizes: Record<string, string> = {
  default: "h-10 px-4 py-2",
  sm: "h-9 rounded-md px-3",
  lg: "h-11 px-8",
  icon: "h-10 w-10",
}

const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "default", size = "default", ...props }, ref) => (
    <button
      ref={ref}
      className={`${base} ${variants[variant]} ${sizes[size]} ${className ?? ""}`}
      {...props}
    />
  ),
)

Button.displayName = "Button"

export { Button }
export type { ButtonProps }
