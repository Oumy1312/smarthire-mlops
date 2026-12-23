import type { ReactNode } from "react"

type SpaceShellProps = {
  eyebrow: string
  title: string
  text: string
  children: ReactNode
}

/** Habillage des espaces candidat et entreprise. */
export function SpaceShell({ eyebrow, title, text, children }: SpaceShellProps) {
  return (
    <section className="mx-auto w-full max-w-6xl px-4 py-12 sm:px-6 sm:py-16">
      <p className="text-sm font-semibold uppercase tracking-[0.16em] text-pine">{eyebrow}</p>
      <h1 className="mt-3 max-w-3xl font-display text-4xl text-ink sm:text-5xl">{title}</h1>
      <p className="mt-4 max-w-2xl text-lg text-ink-soft">{text}</p>
      <div className="mt-10">{children}</div>
    </section>
  )
}
