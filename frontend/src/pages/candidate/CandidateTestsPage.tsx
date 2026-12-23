import { useEffect, useState } from "react"
import { Navigate } from "react-router-dom"
import { AssistantPanel } from "../../components/assistant/AssistantPanel"
import { CandidateNav } from "../../components/candidate/CandidateNav"
import { loadHistory, type History } from "../../lib/analysis"
import { useAuth } from "../../lib/auth"
import { tokenOrThrow } from "../../lib/jobs"
import { usePageTitle } from "../../lib/usePageTitle"

/** Page des tests de compatibilité. Ils ne sont jamais transmis à l'entreprise. */
export function CandidateTestsPage() {
  usePageTitle("Tests privés")
  const { user, ready } = useAuth()
  const [history, setHistory] = useState<History | null>(null)
  const [error, setError] = useState("")

  useEffect(() => {
    if (!user || user.role !== "candidat") return
    let cancelled = false
    loadHistory(tokenOrThrow())
      .then((loaded) => {
        if (!cancelled) setHistory(loaded)
      })
      .catch((caught: unknown) => {
        if (!cancelled) setError(caught instanceof Error ? caught.message : "Impossible de charger les tests.")
      })
    return () => {
      cancelled = true
    }
  }, [user])

  if (!ready) return <p className="px-6 py-16 text-ink-soft">Chargement…</p>
  if (!user) return <Navigate to="/connexion?next=/candidat/tests" replace />
  if (user.role === "entreprise") return <Navigate to="/entreprise" replace />

  const checks = history?.checks ?? []

  return (
    <section className="mx-auto w-full max-w-6xl px-4 py-12 sm:px-6 sm:py-16">
      <CandidateNav />
      <h1 className="mt-8 font-display text-4xl text-ink">Tests privés</h1>
      <p className="mt-3 max-w-2xl text-ink-soft">
        Ces tests restent chez vous. L'entreprise ne les voit pas et ils n'avancent pas le suivi d'une candidature.
      </p>
      {error ? <p className="mt-6 rounded-2xl bg-warn-bg px-4 py-3 text-sm text-warn">{error}</p> : null}
      {!history ? <p className="mt-8 text-sm text-ink-soft">Chargement des tests…</p> : null}
      {history && checks.length === 0 ? (
        <p className="mt-8 rounded-xl border border-dashed border-line px-6 py-10 text-sm text-ink-soft">Aucun test privé pour le moment.</p>
      ) : null}
      {history && checks.length > 0 ? (
        <ul className="mt-8 space-y-4">
          {checks.map((item) => (
            <li key={item.id} className="rounded-xl bg-paper-2 p-5 ring-1 ring-line sm:p-6">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-pine">Test privé · non transmis</p>
              <h2 className="mt-1 font-display text-2xl">{item.job_title}</h2>
              <p className="mt-1 text-sm">{item.verdict}</p>
              {(item.findings ?? []).map((finding) => (
                <p key={`${finding.label}-${finding.status_label}`} className="mt-2 text-sm">
                  <span className="font-semibold">{finding.label}</span> · {finding.status_label}
                  {finding.excerpt ? <span className="mt-1 block text-ink-soft">« {finding.excerpt} »</span> : null}
                </p>
              ))}
              {item.recommendations.length > 0 ? (
                <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-ink-soft">
                  {item.recommendations.map((advice) => (
                    <li key={advice}>{advice}</li>
                  ))}
                </ul>
              ) : null}
              {(item.findings ?? []).length === 0 && item.undetected_skills.length > 0 ? (
                <p className="mt-2 text-sm text-ink-soft">Non détectée : {item.undetected_skills.join(", ")}</p>
              ) : null}
              <AssistantPanel checkId={item.id} suggestions={["Que signifie ce verdict ?", "Quelles compétences améliorer ?"]} />
            </li>
          ))}
        </ul>
      ) : null}
    </section>
  )
}
