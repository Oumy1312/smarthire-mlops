import { useEffect, useState } from "react"
import { Navigate } from "react-router-dom"
import { ApplicationSteps, InterviewStatus } from "../../components/applications/ApplicationProgress"
import { CandidateNav } from "../../components/candidate/CandidateNav"
import { loadHistory, withdrawApplication, type History } from "../../lib/analysis"
import { useAuth } from "../../lib/auth"
import { tokenOrThrow } from "../../lib/jobs"
import { usePageTitle } from "../../lib/usePageTitle"

/** Page du suivi : uniquement les candidatures transmises, avec leur avancement. */
export function CandidateTrackingPage() {
  usePageTitle("Suivi des candidatures")
  const { user, ready } = useAuth()
  const [history, setHistory] = useState<History | null>(null)
  const [withdrawing, setWithdrawing] = useState<number | null>(null)
  const [error, setError] = useState("")

  useEffect(() => {
    if (!user || user.role !== "candidat") return
    let cancelled = false
    loadHistory(tokenOrThrow())
      .then((loaded) => {
        if (!cancelled) setHistory(loaded)
      })
      .catch((caught: unknown) => {
        if (!cancelled) setError(caught instanceof Error ? caught.message : "Impossible de charger le suivi.")
      })
    return () => {
      cancelled = true
    }
  }, [user])

  if (!ready) return <p className="px-6 py-16 text-ink-soft">Chargement…</p>
  if (!user) return <Navigate to="/connexion?next=/candidat/suivi" replace />
  if (user.role === "entreprise") return <Navigate to="/entreprise" replace />

  const applications = history?.applications ?? []

  return (
    <section className="mx-auto w-full max-w-6xl px-4 py-12 sm:px-6 sm:py-16">
      <CandidateNav />
      <h1 className="mt-8 font-display text-4xl text-ink">Suivi des candidatures</h1>
      <p className="mt-3 max-w-2xl text-ink-soft">
        Les candidatures que vous avez envoyées. L'entreprise les voit dans son classement. Aucun score ne vous est communiqué.
      </p>
      {error ? <p className="mt-6 rounded-2xl bg-warn-bg px-4 py-3 text-sm text-warn">{error}</p> : null}
      {!history ? <p className="mt-8 text-sm text-ink-soft">Chargement du suivi…</p> : null}
      {history && applications.length === 0 ? (
        <p className="mt-8 rounded-xl border border-dashed border-line px-6 py-10 text-sm text-ink-soft">
          Aucune candidature transmise. Un test privé n'apparaît pas ici.
        </p>
      ) : null}
      {history && applications.length > 0 ? (
        <ul className="mt-8 space-y-4">
          {applications.map((item) => (
            <li key={item.id} className="rounded-xl bg-paper-2 p-5 ring-1 ring-line sm:p-6">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-pine">{item.company_name}</p>
              <h2 className="mt-1 font-display text-2xl">{item.job_title}</h2>
              <div className="mt-3">
                <InterviewStatus granted={item.interview_granted} />
              </div>
              <p className="mt-1 text-sm text-ink-soft">Transmise le {formatDate(item.created_at)}.</p>
              <ApplicationSteps granted={item.interview_granted} />
              {item.interview_granted ? (
                <div className="mt-4 rounded-xl border-l-4 border-l-grant bg-grant-soft px-4 py-4" role="status">
                  <p className="text-xs font-semibold uppercase tracking-[0.14em] text-grant">Notification</p>
                  <p className="mt-2 font-display text-xl text-grant">Entretien accordé</p>
                  <p className="mt-1 text-sm text-ink-soft">
                    {item.company_name} vous propose un entretien pour {item.job_title}. Préparez ces questions. Aucun score ne vous est transmis.
                  </p>
                  <ol className="mt-3 list-decimal space-y-2 pl-5 text-sm">
                    {item.questions.map((question) => (
                      <li key={question.id}>{question.text}</li>
                    ))}
                  </ol>
                </div>
              ) : (
                <p className="mt-4 text-sm text-ink-soft">
                  Les exemples de questions d'entretien apparaîtront ici lorsque l'entreprise vous aura accordé un entretien.
                </p>
              )}
              {withdrawing === item.id ? (
                <button
                  type="button"
                  onClick={() => {
                    withdrawApplication(tokenOrThrow(), item.id)
                      .then(() => loadHistory(tokenOrThrow()))
                      .then((loaded) => {
                        setHistory(loaded)
                        setWithdrawing(null)
                      })
                      .catch((caught: unknown) => setError(caught instanceof Error ? caught.message : "Retrait impossible."))
                  }}
                  className="mt-4 rounded-full bg-clay px-4 py-2 text-sm font-semibold text-paper"
                >
                  Confirmer le retrait
                </button>
              ) : (
                <button type="button" onClick={() => setWithdrawing(item.id)} className="mt-4 text-sm font-semibold text-pine">
                  Retirer la candidature
                </button>
              )}
            </li>
          ))}
        </ul>
      ) : null}
    </section>
  )
}

function formatDate(value: string) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return "date indisponible"
  return new Intl.DateTimeFormat("fr-FR", { dateStyle: "long" }).format(date)
}
