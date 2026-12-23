import { trust } from "../../lib/content"

/** Limites du produit : aide, cloisonnement des données, critères sensibles exclus. */
export function Trust() {
  return (
    <section id={trust.id} className="scroll-mt-24">
      <div className="mx-auto w-full max-w-6xl px-4 py-16 sm:px-6">
        <p className="text-sm font-semibold uppercase tracking-[0.16em] text-pine">{trust.eyebrow}</p>
        <h2 className="mt-3 max-w-2xl font-display text-3xl text-ink sm:text-4xl">{trust.title}</h2>
        <ul className="mt-10 grid gap-4 md:grid-cols-3">
          {trust.items.map((item) => (
            <li key={item.title} className="rounded-xl bg-paper-2 p-6 ring-1 ring-line">
              <h3 className="text-lg font-semibold">{item.title}</h3>
              <p className="mt-3 text-sm leading-6 text-ink-soft">{item.text}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
