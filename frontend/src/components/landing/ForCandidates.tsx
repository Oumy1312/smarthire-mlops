import { Link } from "react-router-dom"
import { forCandidates } from "../../lib/content"
import { ActionLink } from "../ui/ActionLink"

/** Parcours candidat : postuler, tester son CV, recevoir des conseils. */
export function ForCandidates() {
  return (
    <section id={forCandidates.id} className="scroll-mt-24 bg-ink text-paper">
      <div className="mx-auto w-full max-w-6xl px-4 py-16 sm:px-6">
        <p className="text-sm font-semibold uppercase tracking-[0.16em] text-sand">{forCandidates.eyebrow}</p>
        <div className="mt-3 flex flex-col justify-between gap-6 md:flex-row md:items-end">
          <div className="max-w-2xl">
            <h2 className="font-display text-3xl sm:text-4xl">{forCandidates.title}</h2>
            <p className="mt-4 text-paper/75">{forCandidates.text}</p>
          </div>
          <div className="flex flex-col gap-3 sm:flex-row">
            <ActionLink to="/inscription?role=candidat" variant="ghost">
              Espace candidat
            </ActionLink>
            <Link to="/candidat" className="inline-flex min-h-11 items-center justify-center px-4 text-sm font-semibold text-paper underline-offset-4 hover:underline">
              Voir l'espace
            </Link>
          </div>
        </div>
        <ul className="mt-10 grid gap-4 sm:grid-cols-2">
          {forCandidates.features.map((feature) => (
            <li key={feature.title} className="rounded-xl bg-white/10 p-6 ring-1 ring-white/15">
              <h3 className="text-lg font-semibold">{feature.title}</h3>
              <p className="mt-2 text-sm leading-6 text-paper/75">{feature.text}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
