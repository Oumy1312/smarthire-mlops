import { forCompanies } from "../../lib/content"
import { ActionLink } from "../ui/ActionLink"

/** Ce que l'entreprise pourra faire : postes, score, top 10, questions. */
export function ForCompanies() {
  return (
    <section id={forCompanies.id} className="scroll-mt-24">
      <div className="mx-auto w-full max-w-6xl px-4 py-16 sm:px-6">
        <p className="text-sm font-semibold uppercase tracking-[0.16em] text-pine">{forCompanies.eyebrow}</p>
        <div className="mt-3 flex flex-col justify-between gap-6 md:flex-row md:items-end">
          <div className="max-w-2xl">
            <h2 className="font-display text-3xl text-ink sm:text-4xl">{forCompanies.title}</h2>
            <p className="mt-4 text-ink-soft">{forCompanies.text}</p>
          </div>
          <div className="flex flex-col gap-3 sm:flex-row">
            <ActionLink to="/inscription?role=entreprise">Espace entreprise</ActionLink>
            <ActionLink to="/entreprise" variant="ghost">
              Voir l'espace
            </ActionLink>
          </div>
        </div>
        <ul className="mt-10 grid gap-4 sm:grid-cols-2">
          {forCompanies.features.map((feature) => (
            <li key={feature.title} className="rounded-xl bg-moss/70 p-6">
              <h3 className="text-lg font-semibold text-pine-dark">{feature.title}</h3>
              <p className="mt-2 text-sm leading-6 text-ink-soft">{feature.text}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
