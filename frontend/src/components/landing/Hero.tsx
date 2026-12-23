import { hero } from "../../lib/content"
import { ActionLink } from "../ui/ActionLink"

const statusTone: Record<string, string> = {
  présente: "bg-moss text-pine-dark",
  équivalente: "bg-paper text-ink",
  "non détectée": "bg-paper text-ink-soft ring-1 ring-line",
}

/** Accroche et deux entrées : recruter, ou chercher un emploi. */
export function Hero() {
  return (
    <section className="mx-auto grid w-full max-w-6xl items-center gap-10 px-4 py-14 sm:px-6 lg:grid-cols-[1.1fr_0.9fr] lg:py-20">
      <div>
        <p className="text-sm font-semibold uppercase tracking-[0.16em] text-pine">{hero.eyebrow}</p>
        <h1 className="mt-4 max-w-xl font-display text-4xl leading-tight text-ink sm:text-5xl">{hero.title}</h1>
        <p className="mt-5 max-w-xl text-lg text-ink-soft">{hero.text}</p>
        <div className="mt-8 flex flex-col gap-3 sm:flex-row">
          <ActionLink to="/inscription?role=entreprise" className="sm:min-w-44">
            {hero.recruit}
          </ActionLink>
          <ActionLink to="/inscription?role=candidat" variant="ghost" className="sm:min-w-52">
            {hero.seek}
          </ActionLink>
        </div>
      </div>

      <aside className="rounded-xl bg-pine-dark p-6 text-paper sm:p-8">
        <p className="text-xs font-semibold uppercase tracking-[0.16em] text-moss">{hero.exampleLabel}</p>
        <p className="mt-3 font-display text-2xl">{hero.exampleJob}</p>
        <p className="mt-2 text-sm text-paper/80">{hero.exampleNote}</p>
        <ul className="mt-6 space-y-3">
          {hero.statuses.map((item) => (
            <li key={item.label} className="rounded-2xl bg-white/10 px-4 py-3">
              <div className="flex items-center justify-between gap-3">
                <span className="font-medium">{item.label}</span>
                <span className={`rounded-full px-3 py-1 text-xs font-semibold ${statusTone[item.status]}`}>
                  {item.status}
                </span>
              </div>
              <p className="mt-2 text-sm text-paper/75">{item.detail}</p>
            </li>
          ))}
        </ul>
      </aside>
    </section>
  )
}
