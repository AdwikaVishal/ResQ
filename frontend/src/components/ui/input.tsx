import { forwardRef, type ComponentPropsWithRef, type HTMLAttributes } from "react"

interface InputProps extends ComponentPropsWithRef<"input"> {
  label?: string
  error?: string
}

const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ className, label, error, id, ...props }, ref) => {
    const inputId = id || `input-${Math.random().toString(36).slice(2)}`
    return (
      <div className="space-y-1">
        {label && (
          <label htmlFor={inputId} className="block text-sm font-medium text-charcoal-700">
            {label}
          </label>
        )}
        <input
          ref={ref}
          id={inputId}
          className={`block w-full rounded-md border border-charcoal-200 bg-charcoal-50 text-charcoal-900
            placeholder:text-charcoal-400 focus:ring-2 focus:ring-resq-600 focus:border-resq-600
            outline-none disabled:bg-charcoal-100 disabled:opacity-60
            ${error ? "border-danger-600" : ""} ${className ?? ""}`}
          {...props}
        />
        {error && (
          <p className="text-xs text-danger-600">{error}</p>
        )}
      </div>
    )
  },
)

Input.displayName = "Input"

export { Input }
export type { InputProps }

interface LabelProps extends HTMLAttributes<HTMLLabelElement> {
  required?: boolean
}

const Label = forwardRef<HTMLLabelElement, LabelProps>(({ className, required, ...props }, ref) => (
  <label ref={ref} className={`block text-sm font-medium text-charcoal-700 ${className ?? ""}`} {...props}>
    {required && <span className="text-danger-600 ml-0.5">*</span>}
  </label>
))

Label.displayName = "Label"

export { Label }
