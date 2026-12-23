import { type FormEvent, useState } from "react"
import { EXPERIENCE_LABELS, type ExperienceLevel, type Job, type JobInput } from "../../lib/jobs"

const fieldClass = "mt-2 w-full rounded-2xl border border-line bg-paper px-4 py-3"

export type JobDraft = {
  title: string
  description: string
  experienceLevel: ExperienceLevel
  requiredSkills: string[]
  wishedSkills: string[]
}

export function draftFromJob(job: Job): JobDraft {
  return {
    title: job.title,
    description: job.description,
    experienceLevel: job.experienceLevel,
    requiredSkills: job.requirements.filter((item) => item.kind === "obligatoire").map((item) => item.label),
    wishedSkills: job.requirements.filter((item) => item.kind === "souhaitee").map((item) => item.label),
  }
}

export const emptyDraft: JobDraft = {
  title: "",
  description: "",
  experienceLevel: "confirme",
  requiredSkills: [""],
  wishedSkills: [""],
}

type JobFormProps = {
  initial: JobDraft
  submitLabel: string
  onCancel: () => void
  onSubmit: (input: JobInput) => Promise<void>
}

/** Formulaire de création ou de modification d'un poste. */
export function JobForm({ initial, submitLabel, onCancel, onSubmit }: JobFormProps) {
  const [draft, setDraft] = useState(initial)
  const [error, setError] = useState("")
  const [pending, setPending] = useState(false)

  function updateSkill(kind: "requiredSkills" | "wishedSkills", index: number, value: string) {
    setDraft((current) => {
      const next = [...current[kind]]
      next[index] = value
      return { ...current, [kind]: next }
    })
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const requirements = [
      ...draft.requiredSkills.filter((label) => label.trim()).map((label) => ({ label, kind: "obligatoire" as const })),
      ...draft.wishedSkills.filter((label) => label.trim()).map((label) => ({ label, kind: "souhaitee" as const })),
    ]
    if (!requirements.some((item) => item.kind === "obligatoire")) {
      setError("Ajoutez au moins une compétence obligatoire.")
      return
    }
    setError("")
    setPending(true)
    try {
      await onSubmit({
        title: draft.title,
        description: draft.description,
        experienceLevel: draft.experienceLevel,
        requirements,
      })
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Enregistrement impossible.")
    } finally {
      setPending(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="rounded-xl bg-paper-2 p-6 ring-1 ring-line">
      <label className="block text-sm font-medium">
        Titre du poste
        <input
          required
          minLength={3}
          maxLength={120}
          value={draft.title}
          onChange={(event) => setDraft((current) => ({ ...current, title: event.target.value }))}
          className={fieldClass}
        />
      </label>
      <label className="mt-4 block text-sm font-medium">
        Description
        <textarea
          required
          minLength={20}
          maxLength={4000}
          rows={5}
          value={draft.description}
          onChange={(event) => setDraft((current) => ({ ...current, description: event.target.value }))}
          className={fieldClass}
        />
        <span className="mt-1 block text-xs text-ink-soft">Au moins 20 caractères.</span>
      </label>
      <label className="mt-4 block text-sm font-medium">
        Niveau d'expérience
        <select
          value={draft.experienceLevel}
          onChange={(event) => setDraft((current) => ({ ...current, experienceLevel: event.target.value as ExperienceLevel }))}
          className={fieldClass}
        >
          {Object.entries(EXPERIENCE_LABELS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </label>
      <SkillFields
        title="Compétences obligatoires"
        values={draft.requiredSkills}
        onChange={(requiredSkills) => setDraft((current) => ({ ...current, requiredSkills }))}
        onEdit={(index, value) => updateSkill("requiredSkills", index, value)}
      />
      <SkillFields
        title="Compétences souhaitées"
        values={draft.wishedSkills}
        onChange={(wishedSkills) => setDraft((current) => ({ ...current, wishedSkills }))}
        onEdit={(index, value) => updateSkill("wishedSkills", index, value)}
      />
      {error ? <p className="mt-4 rounded-2xl bg-warn-bg px-4 py-3 text-sm text-warn">{error}</p> : null}
      <div className="mt-5 flex flex-col gap-2 sm:flex-row">
        <button
          type="submit"
          disabled={pending}
          className="inline-flex min-h-12 items-center justify-center rounded-full bg-pine-dark px-5 text-sm font-semibold text-paper disabled:opacity-60"
        >
          {pending ? "Enregistrement…" : submitLabel}
        </button>
        <button
          type="button"
          onClick={onCancel}
          className="inline-flex min-h-12 items-center justify-center rounded-full px-5 text-sm font-semibold ring-1 ring-line"
        >
          Annuler
        </button>
      </div>
    </form>
  )
}

type SkillFieldsProps = {
  title: string
  values: string[]
  onChange: (values: string[]) => void
  onEdit: (index: number, value: string) => void
}

function SkillFields({ title, values, onChange, onEdit }: SkillFieldsProps) {
  return (
    <fieldset className="mt-5">
      <legend className="text-sm font-medium">{title}</legend>
      <p className="mt-1 text-xs text-ink-soft">Une compétence par champ. Une virgule les sépare automatiquement.</p>
      <div className="mt-2 space-y-2">
        {values.map((value, index) => (
          <div key={`${title}-${index}`} className="flex gap-2">
            <input
              value={value}
              onChange={(event) => onEdit(index, event.target.value)}
              className="w-full rounded-2xl border border-line bg-paper px-4 py-3"
              aria-label={`${title} ${index + 1}`}
            />
            {values.length > 1 ? (
              <button
                type="button"
                onClick={() => onChange(values.filter((_, itemIndex) => itemIndex !== index))}
                className="rounded-full px-3 text-sm text-ink-soft ring-1 ring-line"
              >
                Retirer
              </button>
            ) : null}
          </div>
        ))}
      </div>
      <button
        type="button"
        onClick={() => onChange([...values, ""])}
        className="mt-2 text-sm font-semibold text-pine-dark"
      >
        Ajouter une compétence
      </button>
    </fieldset>
  )
}
