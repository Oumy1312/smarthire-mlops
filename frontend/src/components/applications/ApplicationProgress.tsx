import { useState } from "react"

const STEPS = [
  { label: "Envoyée", detail: "Le CV a été transmis." },
  { label: "Chez l'entreprise", detail: "L'entreprise peut ouvrir la candidature." },
  { label: "Entretien", detailGranted: "Accordé. Les questions sont prêtes.", detailWaiting: "Pas encore accordé." },
]

export function progressLabel(granted: boolean) {
  return granted ? "Entretien accordé" : "Chez l'entreprise"
}

/** Pastille d'état. Le vert est réservé à l'entretien accordé. */
export function InterviewStatus({ granted }: { granted: boolean }) {
  return (
    <p className={granted ? "w-fit rounded-md bg-grant-soft px-2.5 py-1 text-sm font-semibold text-grant" : "w-fit rounded-md bg-paper px-2.5 py-1 text-sm font-semibold text-ink-soft ring-1 ring-line"}>
      {progressLabel(granted)}
    </p>
  )
}

/** Les trois étapes d'une candidature transmise. Un test privé n'entre pas dans ce suivi. */
export function ApplicationSteps({ granted }: { granted: boolean }) {
  return (
    <ol className="mt-4 grid gap-3 sm:grid-cols-3">
      {STEPS.map((step, index) => {
        const grantedStep = index === 2 && granted
        const done = index < 2 || granted
        const detail = index < 2 ? step.detail : granted ? step.detailGranted : step.detailWaiting
        const tone = grantedStep ? "bg-grant-soft ring-grant/25" : done ? "bg-moss ring-pine/15" : "bg-paper ring-line"
        return (
          <li key={step.label} className={`rounded-xl px-3 py-3 ring-1 ${tone}`}>
            <p className={`text-xs font-semibold uppercase tracking-[0.12em] ${grantedStep ? "text-grant" : "text-pine"}`}>Étape {index + 1}</p>
            <p className={`mt-1 text-sm font-semibold ${grantedStep ? "text-grant" : ""}`}>{step.label}</p>
            <p className={`mt-1 text-xs ${grantedStep ? "text-grant" : "text-ink-soft"}`}>{detail}</p>
          </li>
        )
      })}
    </ol>
  )
}

/** Bouton du classement entreprise : une candidature à la fois. */
export function ApplicationProgress({ granted }: { granted: boolean }) {
  const [open, setOpen] = useState(false)

  return (
    <div className="mt-4">
      <button
        type="button"
        aria-expanded={open}
        onClick={() => setOpen((value) => !value)}
        className="rounded-full px-4 py-2 text-sm font-semibold ring-1 ring-line"
      >
        {open ? "Masquer le suivi" : "Suivre la candidature"}
      </button>
      {open ? <ApplicationSteps granted={granted} /> : null}
    </div>
  )
}
