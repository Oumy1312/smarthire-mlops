import { useEffect, useState } from "react"
import { Link, Navigate } from "react-router-dom"
import { DeleteAccount } from "../../components/account/DeleteAccount"
import { api } from "../../lib/api"
import { loadHistory, saveCompanyDescription, saveWeights, WEIGHT_LABELS, type ScoreWeights } from "../../lib/analysis"
import { JobForm, draftFromJob, emptyDraft } from "../../components/jobs/JobForm"
import { SpaceShell } from "../../components/layout/SpaceShell"
import { useAuth } from "../../lib/auth"
import { brand } from "../../lib/content"
import { EXPERIENCE_LABELS, listMyJobs, createJob, tokenOrThrow, updateJob, type Job, type JobInput, type JobStatus } from "../../lib/jobs"
import { usePageTitle } from "../../lib/usePageTitle"

/** Tableau de bord : créer, modifier et clôturer les postes de l'entreprise connectée. */
export function CompanySpacePage() {
  usePageTitle("Espace entreprise")
  const { user, ready } = useAuth()
  const [jobs, setJobs] = useState<Job[]>([])
  const [mode, setMode] = useState<"new" | number | null>(null)
  const [closingId, setClosingId] = useState<number | null>(null)
  const [counts, setCounts] = useState<Record<number, number>>({})
  const [error, setError] = useState("")

  useEffect(() => {
    if (!user || user.role !== "entreprise") return
    let cancelled = false
    const token = tokenOrThrow()
    listMyJobs(token)
      .then((loaded) => {
        if (!cancelled) setJobs(loaded)
      })
      .catch((caught: unknown) => {
        if (!cancelled) setError(caught instanceof Error ? caught.message : "Impossible de charger les postes.")
      })
    loadHistory(token)
      .then((loaded) => {
        if (cancelled) return
        setCounts(Object.fromEntries(loaded.jobs.map((job) => [job.id, job.applications_count])))
      })
      .catch(() => undefined)
    return () => {
      cancelled = true
    }
  }, [user])

  if (!ready) return <p className="px-6 py-16 text-ink-soft">Chargement…</p>
  if (!user) return <Navigate to="/connexion?next=/entreprise" replace />
  if (user.role !== "entreprise") return <Navigate to="/candidat" replace />

  const openCount = jobs.filter((job) => job.status === "ouvert").length
  const edited = typeof mode === "number" ? jobs.find((job) => job.id === mode) : undefined

  async function reload() {
    setJobs(await listMyJobs(tokenOrThrow()))
  }

  async function save(input: JobInput) {
    const token = tokenOrThrow()
    if (mode === "new") await createJob(token, input)
    else if (edited) await updateJob(token, edited.id, input, edited.status)
    setMode(null)
    await reload()
  }

  async function changeStatus(job: Job, status: JobStatus) {
    setError("")
    setClosingId(null)
    try {
      await updateJob(
        tokenOrThrow(),
        job.id,
        {
          title: job.title,
          description: job.description,
          experienceLevel: job.experienceLevel,
          requirements: job.requirements.map((item) => ({ label: item.label, kind: item.kind })),
        },
        status,
      )
      await reload()
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Modification impossible.")
    }
  }

  return (
    <SpaceShell
      eyebrow={user.companyName ?? "Entreprise"}
      title="Vos postes"
      text="Publiez plusieurs offres, puis ouvrez le classement de chacune. Le score reste une aide, visible seulement ici."
    >
      <p className="border-l-2 border-pine bg-paper-2 px-4 py-3 text-sm text-ink-soft">{brand.disclaimer}</p>
      <CompanyProfile initial={user.companyName ?? ""} />
      <WeightSettings />
      <ul className="mt-6 grid gap-4 sm:grid-cols-2">
        <li className="rounded-xl bg-paper-2 p-5 ring-1 ring-line">
          <p className="text-sm text-ink-soft">Postes ouverts</p>
          <p className="mt-2 font-display text-4xl text-pine-dark">{openCount}</p>
        </li>
        <li className="rounded-xl bg-paper-2 p-5 ring-1 ring-line">
          <p className="text-sm text-ink-soft">Postes clôturés</p>
          <p className="mt-2 font-display text-4xl text-pine-dark">{jobs.length - openCount}</p>
        </li>
      </ul>

      <div className="mt-6 flex justify-end">
        <button
          type="button"
          onClick={() => setMode("new")}
          className="inline-flex min-h-12 items-center justify-center rounded-full bg-pine-dark px-5 text-sm font-semibold text-paper"
        >
          Nouveau poste
        </button>
      </div>

      {error ? <p className="mt-4 rounded-2xl bg-warn-bg px-4 py-3 text-sm text-warn">{error}</p> : null}

      {mode !== null && (mode === "new" || edited) ? (
        <div className="mt-6">
          <JobForm
            key={mode}
            initial={edited ? draftFromJob(edited) : emptyDraft}
            submitLabel={mode === "new" ? "Publier le poste" : "Enregistrer les modifications"}
            onCancel={() => setMode(null)}
            onSubmit={save}
          />
        </div>
      ) : null}

      {jobs.length === 0 ? (
        <div className="mt-6 rounded-xl border border-dashed border-line bg-paper-2 px-6 py-12 text-center">
          <h2 className="font-display text-2xl">Aucun poste pour le moment</h2>
          <p className="mx-auto mt-3 max-w-md text-sm text-ink-soft">Créez une première offre avec ses compétences obligatoires et souhaitées.</p>
        </div>
      ) : (
        <ul className="mt-6 space-y-4">
          {jobs.map((job) => (
            <li key={job.id} className="rounded-xl bg-paper-2 p-6 ring-1 ring-line">
              <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-start">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.14em] text-pine">
                    {job.status === "ouvert" ? "Ouvert" : "Clôturé"} · {EXPERIENCE_LABELS[job.experienceLevel]}
                  </p>
                  <h2 className="mt-2 font-display text-2xl">{job.title}</h2>
                  <p className="mt-2 text-sm leading-6 text-ink-soft">{job.description}</p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <Link to={`/entreprise/postes/${job.id}`} className="rounded-full bg-pine-dark px-4 py-2 text-sm font-semibold text-paper">
                    Candidatures{counts[job.id] ? ` (${counts[job.id]})` : ""}
                  </Link>
                  <button type="button" onClick={() => setMode(job.id)} className="rounded-full px-4 py-2 text-sm font-semibold ring-1 ring-line">
                    Modifier
                  </button>
                  {job.status === "ouvert" ? (
                    closingId === job.id ? (
                      <button type="button" onClick={() => changeStatus(job, "cloture")} className="rounded-full bg-clay px-4 py-2 text-sm font-semibold text-paper">
                        Confirmer la clôture
                      </button>
                    ) : (
                      <button type="button" onClick={() => setClosingId(job.id)} className="rounded-full bg-clay px-4 py-2 text-sm font-semibold text-paper">
                        Clôturer
                      </button>
                    )
                  ) : (
                    <button type="button" onClick={() => changeStatus(job, "ouvert")} className="rounded-full bg-pine-dark px-4 py-2 text-sm font-semibold text-paper">
                      Rouvrir
                    </button>
                  )}
                </div>
              </div>
              <SkillLine title="Obligatoires" labels={job.requirements.filter((item) => item.kind === "obligatoire").map((item) => item.label)} />
              <SkillLine title="Souhaitées" labels={job.requirements.filter((item) => item.kind === "souhaitee").map((item) => item.label)} />
            </li>
          ))}
        </ul>
      )}
      <DeleteAccount />
    </SpaceShell>
  )
}

const DEFAULT_WEIGHTS: ScoreWeights = {
  technical: 0.45,
  experience: 0.2,
  education: 0.15,
  soft: 0.1,
  semantic: 0.1,
}

function CompanyProfile({ initial }: { initial: string }) {
  const [description, setDescription] = useState("")
  const [notice, setNotice] = useState("")
  const [pending, setPending] = useState(false)

  useEffect(() => {
    let cancelled = false
    api<{ company_description: string | null }>("/auth/me", { token: tokenOrThrow() })
      .then((me) => {
        if (!cancelled) setDescription(me.company_description ?? "")
      })
      .catch(() => undefined)
    return () => {
      cancelled = true
    }
  }, [initial])

  async function save() {
    setPending(true)
    setNotice("")
    try {
      await saveCompanyDescription(tokenOrThrow(), description)
      setNotice("Description enregistrée.")
    } catch (caught: unknown) {
      setNotice(caught instanceof Error ? caught.message : "La description n'a pas été enregistrée.")
    } finally {
      setPending(false)
    }
  }

  return (
    <div className="mt-6 rounded-xl bg-paper-2 p-5 ring-1 ring-line">
      <h2 className="font-display text-2xl">Profil</h2>
      <label className="mt-3 block text-sm font-medium">
        Description de l'entreprise
        <textarea value={description} onChange={(event) => setDescription(event.target.value)} rows={3} maxLength={1000} className="mt-2 w-full rounded-lg border border-line bg-paper px-4 py-3" />
      </label>
      <button type="button" onClick={() => void save()} disabled={pending} className="mt-3 rounded-full bg-pine-dark px-4 py-2 text-sm font-semibold text-paper disabled:opacity-60">
        {pending ? "Enregistrement…" : "Enregistrer le profil"}
      </button>
      {notice ? <p className="mt-3 text-sm text-ink-soft">{notice}</p> : null}
    </div>
  )
}

function WeightSettings() {
  const [weights, setWeights] = useState<ScoreWeights>(DEFAULT_WEIGHTS)
  const [notice, setNotice] = useState("")
  const [pending, setPending] = useState(false)
  const total = Object.values(weights).reduce((sum, value) => sum + value, 0)

  useEffect(() => {
    let cancelled = false
    api<ScoreWeights>("/auth/me/weights", { token: tokenOrThrow() })
      .then((loaded) => {
        if (!cancelled) setWeights(loaded)
      })
      .catch(() => undefined)
    return () => {
      cancelled = true
    }
  }, [])

  async function save() {
    setPending(true)
    setNotice("")
    try {
      setWeights(await saveWeights(tokenOrThrow(), weights))
      setNotice("Poids enregistrés. Ils s'appliquent aux prochaines analyses.")
    } catch (caught: unknown) {
      setNotice(caught instanceof Error ? caught.message : "Les poids n'ont pas été enregistrés.")
    } finally {
      setPending(false)
    }
  }

  return (
    <div className="mt-4 rounded-xl bg-paper-2 p-5 ring-1 ring-line">
      <h2 className="font-display text-2xl">Poids du score</h2>
      <p className="mt-2 text-sm text-ink-soft">Les cinq parts doivent totaliser 100 %. Les scores déjà calculés restent inchangés.</p>
      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        {(Object.keys(DEFAULT_WEIGHTS) as (keyof ScoreWeights)[]).map((key) => (
          <label key={key} className="text-sm font-medium">
            {WEIGHT_LABELS[key]} (%)
            <input
              type="number"
              min={0}
              max={100}
              step={1}
              value={Math.round(weights[key] * 100)}
              onChange={(event) =>
                setWeights((current) => ({ ...current, [key]: Number(event.target.value) / 100 }))
              }
              className="mt-2 w-full rounded-lg border border-line bg-paper px-4 py-3"
            />
          </label>
        ))}
      </div>
      <p className="mt-3 text-sm text-ink-soft">Total : {Math.round(total * 100)} %</p>
      <button type="button" onClick={() => void save()} disabled={pending} className="mt-3 rounded-full bg-pine-dark px-4 py-2 text-sm font-semibold text-paper disabled:opacity-60">
        {pending ? "Enregistrement…" : "Enregistrer les poids"}
      </button>
      {notice ? <p className="mt-3 text-sm text-ink-soft">{notice}</p> : null}
    </div>
  )
}

function SkillLine({ title, labels }: { title: string; labels: string[] }) {
  if (labels.length === 0) return null
  return (
    <p className="mt-4 text-sm text-ink-soft">
      <span className="font-semibold text-ink">{title} : </span>
      {labels.join(", ")}
    </p>
  )
}
