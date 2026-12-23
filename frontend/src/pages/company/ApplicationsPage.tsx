import { useEffect, useState } from "react"
import { Link, Navigate, useParams } from "react-router-dom"
import { ApplicationProgress, InterviewStatus } from "../../components/applications/ApplicationProgress"
import { AssistantPanel } from "../../components/assistant/AssistantPanel"
import { brand } from "../../lib/content"
import {
  downloadRanking,
  downloadSheet,
  grantInterview,
  openCandidateCv,
  listApplications,
  loadApplication,
  saveQuestion,
  scorePercent,
  WEIGHT_LABELS,
  type ApplicationSheet,
  type CompanyList,
} from "../../lib/analysis"
import { useAuth } from "../../lib/auth"
import { tokenOrThrow } from "../../lib/jobs"
import { usePageTitle } from "../../lib/usePageTitle"

/** Classement visible uniquement par l'entreprise du poste, avec l'avertissement de décision. */
export function ApplicationsPage() {
  usePageTitle("Candidatures")
  const { jobId } = useParams()
  const id = Number(jobId)
  const { user, ready } = useAuth()
  const [list, setList] = useState<CompanyList | null>(null)
  const [sheet, setSheet] = useState<ApplicationSheet | null>(null)
  const [error, setError] = useState("")

  useEffect(() => {
    if (!user || user.role !== "entreprise" || !Number.isInteger(id)) return
    let cancelled = false
    listApplications(tokenOrThrow(), id)
      .then((loaded) => {
        if (!cancelled) setList(loaded)
      })
      .catch((caught: unknown) => {
        if (!cancelled) setError(caught instanceof Error ? caught.message : "Impossible de charger les candidatures.")
      })
    return () => {
      cancelled = true
    }
  }, [user, id])

  if (!ready) return <p className="px-6 py-16 text-ink-soft">Chargement…</p>
  if (!user) return <Navigate to="/connexion?next=/entreprise" replace />
  if (user.role !== "entreprise") return <Navigate to="/candidat" replace />
  if (!Number.isInteger(id)) return <Navigate to="/entreprise" replace />

  function rememberGrant(next: ApplicationSheet) {
    setSheet(next)
    setList((current) =>
      current
        ? {
            ...current,
            applications: current.applications.map((item) =>
              item.id === next.application.id ? { ...item, interview_granted: next.application.interview_granted } : item,
            ),
          }
        : current,
    )
  }

  async function openSheet(applicationId: number) {
    setError("")
    try {
      setSheet(await loadApplication(tokenOrThrow(), applicationId))
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : "La fiche est indisponible.")
    }
  }

  return (
    <section className="mx-auto w-full max-w-6xl px-4 py-12 sm:px-6 sm:py-16">
      <Link to="/entreprise" className="text-sm font-semibold text-pine">
        Retour aux postes
      </Link>
      <h1 className="mt-4 font-display text-4xl">Candidatures</h1>
      <p className="mt-4 border-l-2 border-pine bg-paper-2 px-4 py-3 text-sm text-ink-soft">{list?.warning ?? brand.disclaimer}</p>

      {list ? (
        <div className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {Object.entries(list.weights).map(([key, weight]) => (
            <p key={key} className="rounded-2xl bg-paper-2 px-4 py-3 text-sm ring-1 ring-line">
              <span className="block text-ink-soft">{WEIGHT_LABELS[key] ?? key}</span>
              <span className="mt-1 block font-display text-2xl">{Math.round(weight * 100)} %</span>
            </p>
          ))}
        </div>
      ) : null}
      {list ? (
        <p className="mt-4 text-sm text-ink-soft">
          Seuil du verdict : {Math.round(list.threshold * 100)} / 100. Une compétence obligatoire non détectée empêche le verdict « CV adapté ».
          La similarité compare le vocabulaire du CV et celui de l'offre.
        </p>
      ) : null}

      {error ? <p className="mt-4 rounded-2xl bg-warn-bg px-4 py-3 text-sm text-warn">{error}</p> : null}

      <div className="mt-8 flex flex-wrap items-center justify-between gap-3">
        <h2 className="font-display text-3xl">Classement</h2>
        <button
          type="button"
          onClick={() => void downloadRanking(tokenOrThrow(), id).catch((caught: unknown) => setError(caught instanceof Error ? caught.message : "Export impossible."))}
          className="rounded-full px-4 py-2 text-sm font-semibold ring-1 ring-line"
        >
          Exporter le PDF
        </button>
      </div>

      {!list ? (
        <p className="mt-4 text-ink-soft">Chargement des candidatures…</p>
      ) : list.applications.length === 0 ? (
        <p className="mt-4 rounded-xl border border-dashed border-line px-6 py-10 text-center text-sm text-ink-soft">
          Aucune candidature pour ce poste. Un test de compatibilité n'apparaît pas ici.
        </p>
      ) : (
        <ol className="mt-4 space-y-3">
          {list.applications.slice(0, 10).map((item) => (
            <li key={item.id} className="rounded-xl bg-paper-2 p-5 ring-1 ring-line">
              <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.14em] text-pine">Rang {item.rank}</p>
                  <h3 className="mt-1 font-display text-2xl">{item.candidate_name}</h3>
                  <p className="text-sm text-ink-soft">{item.candidate_email}</p>
                  {item.interview_granted ? (
                    <div className="mt-2">
                      <InterviewStatus granted />
                    </div>
                  ) : null}
                </div>
                <div className="sm:text-right">
                  <p className="font-display text-3xl text-pine-dark">{scorePercent(item.score)}</p>
                  <p className="text-sm">{item.verdict}</p>
                </div>
              </div>
              <ApplicationProgress granted={item.interview_granted} />
              <button type="button" onClick={() => void openSheet(item.id)} className="mt-4 text-sm font-semibold text-pine">
                Voir la fiche
              </button>
            </li>
          ))}
        </ol>
      )}

      {sheet ? <Sheet sheet={sheet} onChange={rememberGrant} onError={setError} /> : null}
    </section>
  )
}

function kindLabel(kind: string) {
  if (kind === "obligatoire") return "obligatoire"
  if (kind === "souhaitee") return "souhaitée"
  return kind
}

function Sheet({
  sheet,
  onChange,
  onError,
}: {
  sheet: ApplicationSheet
  onChange: (sheet: ApplicationSheet) => void
  onError: (message: string) => void
}) {
  const application = sheet.application
  return (
    <article className="mt-8 rounded-xl bg-paper-2 p-6 ring-1 ring-line">
      <p className="border-l-2 border-pine bg-paper px-4 py-3 text-sm text-ink-soft">{sheet.warning}</p>
      <h2 className="mt-4 font-display text-3xl">{application.candidate_name}</h2>
      <p className="mt-1 text-sm text-ink-soft">{application.candidate_email}</p>
      <CandidateCv applicationId={application.id} onError={onError} />
      <button
        type="button"
        onClick={() =>
          void downloadSheet(tokenOrThrow(), application.id).catch((caught: unknown) =>
            onError(caught instanceof Error ? caught.message : "La fiche n'a pas pu être exportée."),
          )
        }
        className="mt-3 rounded-full px-4 py-2 text-sm font-semibold ring-1 ring-line"
      >
        Exporter la fiche
      </button>
      <p className="mt-4 font-display text-4xl text-pine-dark">{scorePercent(application.score)}</p>
      <p className="mt-1">{application.verdict}</p>

      <h3 className="mt-6 font-semibold">Sous-scores</h3>
      <ul className="mt-2 space-y-2">
        {Object.entries(application.subscores).map(([key, value]) => (
          <li key={key} className="text-sm">
            <span className="font-semibold">{WEIGHT_LABELS[key] ?? key} : </span>
            {value === null ? "non comptée pour cette offre" : scorePercent(value)}
          </li>
        ))}
      </ul>

      <h3 className="mt-6 font-semibold">Compétences</h3>
      <ul className="mt-2 space-y-3">
        {application.matches.map((match) => (
          <li key={`${match.label}-${match.kind}`} className="rounded-2xl bg-paper px-4 py-3 text-sm ring-1 ring-line">
            <p>
              <span className="font-semibold">{match.label}</span> · {kindLabel(match.kind)} · {match.status_label}
            </p>
            {match.excerpt ? <p className="mt-2 text-ink-soft">« {match.excerpt} »</p> : null}
          </li>
        ))}
      </ul>

      <h3 className="mt-6 font-semibold">Autres critères</h3>
      <ul className="mt-2 space-y-3">
        {application.criteria.map((item) => (
          <li key={item.label} className="rounded-2xl bg-paper px-4 py-3 text-sm ring-1 ring-line">
            <p>
              <span className="font-semibold">{item.label}</span> · {scorePercent(item.points)}
            </p>
            {item.excerpt ? <p className="mt-2 text-ink-soft">« {item.excerpt} »</p> : null}
          </li>
        ))}
      </ul>

      <InterviewGrant sheet={sheet} onChange={onChange} onError={onError} />
      <AssistantPanel
        applicationId={application.id}
        suggestions={["Pourquoi ce résultat ?", "Quelles compétences sont non détectées ?", "Quelles questions poser ?"]}
      />

      <h3 className="mt-6 font-semibold">Questions d'entretien</h3>
      <ul className="mt-2 space-y-4">
        {application.questions.map((question) => (
          <QuestionEditor
            key={question.id}
            applicationId={application.id}
            question={question}
            onSaved={(text) =>
              onChange({
                ...sheet,
                application: {
                  ...application,
                  questions: application.questions.map((item) => (item.id === question.id ? { ...item, text } : item)),
                },
              })
            }
            onError={onError}
          />
        ))}
      </ul>
    </article>
  )
}

function CandidateCv({ applicationId, onError }: { applicationId: number; onError: (message: string) => void }) {
  const [url, setUrl] = useState<string | null>(null)
  const [pending, setPending] = useState(false)

  useEffect(() => {
    setUrl((current) => {
      if (current) URL.revokeObjectURL(current)
      return null
    })
  }, [applicationId])

  useEffect(() => {
    return () => {
      if (url) URL.revokeObjectURL(url)
    }
  }, [url])

  async function open() {
    setPending(true)
    onError("")
    try {
      const next = await openCandidateCv(tokenOrThrow(), applicationId)
      setUrl((current) => {
        if (current) URL.revokeObjectURL(current)
        return next
      })
    } catch (caught: unknown) {
      onError(caught instanceof Error ? caught.message : "Le CV n'a pas pu être ouvert.")
    } finally {
      setPending(false)
    }
  }

  return (
    <div className="mt-4">
      <button
        type="button"
        className="rounded-full bg-pine-dark px-4 py-2 text-sm font-semibold text-paper disabled:opacity-60"
        onClick={() => void open()}
        disabled={pending}
      >
        {pending ? "Ouverture…" : url ? "Recharger le CV" : "Voir le CV"}
      </button>
      {url ? (
        <iframe title="CV du candidat" src={url} className="mt-4 h-[36rem] w-full rounded-xl bg-white ring-1 ring-line" />
      ) : null}
    </div>
  )
}

function InterviewGrant({
  sheet,
  onChange,
  onError,
}: {
  sheet: ApplicationSheet
  onChange: (sheet: ApplicationSheet) => void
  onError: (message: string) => void
}) {
  const application = sheet.application
  const [confirming, setConfirming] = useState(false)
  const [pending, setPending] = useState(false)

  async function grant() {
    setPending(true)
    onError("")
    try {
      const granted = await grantInterview(tokenOrThrow(), application.id)
      onChange({
        ...sheet,
        application: {
          ...application,
          interview_granted: true,
          questions: granted.questions.length > 0 ? granted.questions : application.questions,
        },
      })
      setConfirming(false)
    } catch (caught: unknown) {
      onError(caught instanceof Error ? caught.message : "L'accord d'entretien n'a pas pu être enregistré.")
    } finally {
      setPending(false)
    }
  }

  if (application.interview_granted) {
    return (
      <div className="mt-6 rounded-xl border-l-4 border-l-grant bg-grant-soft px-5 py-4" role="status">
        <p className="text-xs font-semibold uppercase tracking-[0.14em] text-grant">Notification envoyée</p>
        <p className="mt-2 font-display text-2xl text-grant">Entretien accordé</p>
        <p className="mt-2 text-sm text-ink-soft">
          {application.candidate_name} voit ces {application.questions.length} questions dans son espace. Aucun score ne lui est transmis.
        </p>
        <ol className="mt-3 list-decimal space-y-2 pl-5 text-sm">
          {application.questions.map((question) => (
            <li key={question.id}>{question.text}</li>
          ))}
        </ol>
      </div>
    )
  }

  return (
    <div className="mt-6 rounded-xl bg-paper px-5 py-4 ring-1 ring-line">
      <p className="text-xs font-semibold uppercase tracking-[0.14em] text-pine">Notification au candidat</p>
      <p className="mt-2 text-sm text-ink-soft">
        Accorder l'entretien envoie les questions ci-dessous dans l'espace du candidat, sous forme d'une notification. Il ne reçoit pas de score.
      </p>
      {confirming ? (
        <button type="button" onClick={() => void grant()} disabled={pending} className="mt-3 rounded-full bg-pine-dark px-4 py-2 text-sm font-semibold text-paper">
          {pending ? "Enregistrement…" : "Confirmer l'accord"}
        </button>
      ) : (
        <button type="button" onClick={() => setConfirming(true)} className="mt-3 rounded-full px-4 py-2 text-sm font-semibold ring-1 ring-line">
          Accorder l'entretien
        </button>
      )}
    </div>
  )
}

function QuestionEditor({
  applicationId,
  question,
  onSaved,
  onError,
}: {
  applicationId: number
  question: { id: number; text: string; justification?: string }
  onSaved: (text: string) => void
  onError: (message: string) => void
}) {
  const [text, setText] = useState(question.text)
  const [pending, setPending] = useState(false)

  async function save() {
    setPending(true)
    onError("")
    try {
      const saved = await saveQuestion(tokenOrThrow(), applicationId, question.id, text)
      onSaved(saved.text)
    } catch (caught: unknown) {
      onError(caught instanceof Error ? caught.message : "La question n'a pas été enregistrée.")
    } finally {
      setPending(false)
    }
  }

  return (
    <li className="rounded-2xl bg-paper px-4 py-3 ring-1 ring-line">
      {question.justification ? <p className="text-sm text-ink-soft">{question.justification}</p> : null}
      <textarea value={text} onChange={(event) => setText(event.target.value)} rows={3} className="mt-2 w-full bg-transparent text-sm outline-none" />
      <button type="button" onClick={() => void save()} disabled={pending} className="mt-2 text-sm font-semibold text-pine">
        {pending ? "Enregistrement…" : "Enregistrer la question"}
      </button>
    </li>
  )
}
