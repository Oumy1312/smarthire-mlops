import type { ReactNode } from "react"
import { Link } from "react-router-dom"

type Variant = "pine" | "clay" | "ghost"

type ActionLinkProps = {
  to: string
  children: ReactNode
  variant?: Variant
  className?: string
}

const variants: Record<Variant, string> = {
  pine: "bg-pine-dark text-paper hover:bg-pine",
  clay: "bg-clay text-paper hover:bg-clay-dark",
  ghost: "bg-paper-2 text-ink ring-1 ring-line hover:bg-sand",
}

/** Lien d'action commun aux accroches et aux formulaires. */
export function ActionLink({ to, children, variant = "pine", className = "" }: ActionLinkProps) {
  return (
    <Link
      to={to}
      className={`inline-flex min-h-11 items-center justify-center rounded-lg px-4 text-center text-sm font-semibold transition ${variants[variant]} ${className}`}
    >
      {children}
    </Link>
  )
}
