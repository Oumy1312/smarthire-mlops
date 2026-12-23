import { howItWorks } from "../../lib/content"

/** Les trois temps du parcours : déposer, analyser, agir. */
export function HowItWorks() {
  return (
    <section id={howItWorks.id} className="scroll-mt-24 border-y border-line bg-paper-2">
      <div className="mx-auto w-full max-w-6xl px-4 py-16 sm:px-6">
        <p className="text-sm font-semibold uppercase tracking-[0.16em] text-pine">{howItWorks.eyebrow}</p>
        <h2 className="mt-3 font-display text-3xl text-ink sm:text-4xl">{howItWorks.title}</h2>
        <p className="mt-4 max-w-2xl text-ink-soft">{howItWorks.intro}</p>
        <ol className="mt-10 grid gap-4 md:grid-cols-3">
          {howItWorks.steps.map((step) => (
            <li key={step.index} className="rounded-xl bg-paper p-6 ring-1 ring-line">
              <p className="font-display text-3xl text-pine">{step.index}</p>
              <h3 className="mt-4 text-xl font-semibold">{step.title}</h3>
              <p className="mt-3 text-sm leading-6 text-ink-soft">{step.text}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}
