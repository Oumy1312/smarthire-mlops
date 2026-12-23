import { useState, type FormEvent } from "react"
import { AssistantPanel } from "../assistant/AssistantPanel"
import { applyToJob, checkJob, CONSENT_LABEL, type ApplyResult, type CheckResult } from "../../lib/analysis"
import { tokenOrThrow } from "../../lib/jobs"

type Mode = "apply" | "check"

function SkillFindings({ findings }: { findings?: { label: string; status_label: string; excerpt: string }[] }) {
  if (!findings || findings.length === 0) return null
  return (
    <ul className="mt-3 space-y-2">
      {findings.map((item) => (
        <li key={`${item.label}-${item.status_label}`} className="text-sm">
          <span className="font-semibold">{item.label}</span> · {item.status_label}
          {item.excerpt ? <span className="mt-1 block text-ink-soft">« {item.excerpt} »</span> : null}
        </li>
      ))}
    </ul>
  )
}

/** Dépôt du PDF : postuler transmet l'analyse, le test reste privé et sans score. */
export function CvPanel({ mode, jobId, onDone }: { mode: Mode; jobId: number; onDone: () => void }) {
  const [file, setFile] = useState<File | null>(null)
  const [consent, setConsent] = useState(false)
  const [pending, setPending] = useState(false)
  const [error, setError] = useState("")
  const [applyResult, setApplyResult] = useState<ApplyResult | null>(null)
  const [checkResult, setCheckResult] = useState<CheckResult | null>(null)

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (!file || !consent) return
    setPending(true)
    setError("")
    try {
      if (mode === "apply") {
        const result = await applyToJob(tokenOrThrow(), jobId, file)
        setApplyResult(result)
        onDone()
      } else {
        setCheckResult(await checkJob(tokenOrThrow(), jobId, file))
        onDone()
      }
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : "L'analyse n'a pas abouti.")
    } finally {
      setPending(false)
    }
  }

  if (applyResult) {
    return <p className="mt-4 rounded-2xl bg-sand px-4 py-3 text-sm text-pine-dark">{applyResult.message}</p>
  }

  if (checkResult) {
    return (
      <div className="mt-4 rounded-xl bg-paper px-4 py-4 ring-1 ring-line">
        <p className="text-xs font-semibold uppercase tracking-[0.14em] text-pine">Résultat privé</p>
        <p className="mt-2 font-display text-2xl">{checkResult.verdict}</p>
        <p className="mt-2 text-sm text-ink-soft">{checkResult.message}</p>
        <SkillFindings findings={checkResult.findings} />
        {(!checkResult.findings || checkResult.findings.length === 0) && checkResult.undetected_skills.length > 0 ? (
          <p className="mt-3 text-sm">
            <span className="font-semibold">Non détectée : </span>
            {checkResult.undetected_skills.join(", ")}
          </p>
        ) : null}
        {checkResult.recommendations.length > 0 ? (
          <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-ink-soft">
            {checkResult.recommendations.map((advice) => (
              <li key={advice}>{advice}</li>
            ))}
          </ul>
        ) : null}
        <AssistantPanel checkId={checkResult.id} suggestions={["Que signifie ce verdict ?", "Quelles compétences améliorer ?"]} />
      </div>
    )
  }

  return (
    <form onSubmit={(event) => void submit(event)} className="mt-4 rounded-xl bg-paper px-4 py-4 ring-1 ring-line">
      <p className="text-sm text-ink-soft">
        {mode === "apply"
          ? "Postuler transmet votre CV et l'analyse à l'entreprise. Vous ne verrez pas de score."
          : "Ce test ne transmet rien à l'entreprise et n'affiche pas de score."}
      </p>
      <label className="mt-3 block text-sm font-semibold">
        CV au format PDF
        <input
          type="file"
          accept="application/pdf,.pdf"
          className="mt-2 block w-full text-sm font-normal"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
        />
      </label>
      <label className="mt-3 flex items-start gap-2 text-sm">
        <input type="checkbox" checked={consent} onChange={(event) => setConsent(event.target.checked)} className="mt-1" />
        <span>{CONSENT_LABEL}</span>
      </label>
      {error ? <p className="mt-3 text-sm text-warn">{error}</p> : null}
      <button
        type="submit"
        disabled={pending || !file || !consent}
        className="mt-4 rounded-full bg-pine-dark px-4 py-2 text-sm font-semibold text-paper disabled:opacity-50"
      >
        {pending ? "Analyse…" : mode === "apply" ? "Transmettre la candidature" : "Lancer le test"}
      </button>
    </form>
  )
}
