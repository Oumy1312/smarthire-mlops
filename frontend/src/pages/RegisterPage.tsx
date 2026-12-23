import { type FormEvent, useState } from "react"
import { Link, useNavigate, useSearchParams } from "react-router-dom"
import { CriteriaList } from "../components/auth/CriteriaList"
import { ApiError } from "../lib/api"
import { useAuth } from "../lib/auth"
import { authCopy, type UserRole } from "../lib/content"
import { EMAIL_CRITERIA, PASSWORD_CRITERIA, emailFailures, passwordFailures } from "../lib/credentials"
import { usePageTitle } from "../lib/usePageTitle"

const fieldClass = "mt-2 w-full rounded-lg border border-line bg-paper px-4 py-3"

function readRole(value: string | null): UserRole {
  return value === "entreprise" ? "entreprise" : "candidat"
}

/** Inscription réelle. Le compte n'ouvre pas la session : la personne se connecte ensuite. */
export function RegisterPage() {
  usePageTitle("Inscription")
  const navigate = useNavigate()
  const { register, logout } = useAuth()
  const [params] = useSearchParams()
  const roleFromUrl = readRole(params.get("role"))
  const source = params.get("role") ?? ""
  const [picked, setPicked] = useState<{ source: string; role: UserRole } | null>(null)
  const role = picked?.source === source ? picked.role : roleFromUrl
  const [fullName, setFullName] = useState("")
  const [companyName, setCompanyName] = useState("")
  const [companyDescription, setCompanyDescription] = useState("")
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [notice, setNotice] = useState("")
  const [pending, setPending] = useState(false)

  const emailIssues = emailFailures(email)
  const passwordIssues = passwordFailures(password)
  const ready = fullName.trim().length >= 2 && emailIssues.length === 0 && passwordIssues.length === 0 && (role === "candidat" || companyName.trim().length >= 2)

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!ready) {
      setNotice("Complétez les critères avant de créer le compte.")
      return
    }
    setPending(true)
    setNotice("")
    try {
      await register({
        fullName,
        email,
        password,
        role,
        companyName: role === "entreprise" ? companyName : undefined,
        companyDescription: role === "entreprise" ? companyDescription : undefined,
      })
      logout()
      const next = new URLSearchParams({ cree: "1", email: email.trim() })
      navigate(`/connexion?${next.toString()}`, { replace: true })
    } catch (error) {
      setNotice(error instanceof ApiError ? error.message : "Inscription impossible.")
    } finally {
      setPending(false)
    }
  }

  return (
    <section className="mx-auto w-full max-w-xl px-4 py-14 sm:px-6">
      <h1 className="font-display text-4xl text-ink">{authCopy.registerTitle}</h1>
      <p className="mt-3 text-ink-soft">{authCopy.registerText}</p>

      <form onSubmit={onSubmit} className="mt-8 space-y-5 rounded-xl bg-paper-2 p-6 ring-1 ring-line">
        <fieldset>
          <legend className="text-sm font-medium">Je suis</legend>
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            {(["candidat", "entreprise"] as const).map((value) => {
              const item = authCopy.roles[value]
              const selected = role === value
              return (
                <label
                  key={value}
                  className={`cursor-pointer rounded-2xl p-4 ring-1 ${selected ? "bg-moss ring-pine" : "bg-paper ring-line"}`}
                >
                  <input
                    type="radio"
                    name="role"
                    value={value}
                    checked={selected}
                    onChange={() => setPicked({ source, role: value })}
                    className="mr-2 accent-pine-dark"
                  />
                  <span className="font-semibold">{item.title}</span>
                  <span className="mt-2 block text-sm text-ink-soft">{item.text}</span>
                </label>
              )
            })}
          </div>
        </fieldset>

        <label className="block text-sm font-medium">
          Nom
          <input required minLength={2} maxLength={80} value={fullName} onChange={(event) => setFullName(event.target.value)} autoComplete="name" className={fieldClass} />
        </label>

        {role === "entreprise" ? (
          <label className="block text-sm font-medium">
            Nom de l'entreprise
            <input required minLength={2} maxLength={120} value={companyName} onChange={(event) => setCompanyName(event.target.value)} className={fieldClass} />
          </label>
        ) : null}

        {role === "entreprise" ? (
          <label className="block text-sm font-medium">
            Description de l'entreprise
            <textarea
              maxLength={1000}
              value={companyDescription}
              onChange={(event) => setCompanyDescription(event.target.value)}
              rows={3}
              className={fieldClass}
            />
          </label>
        ) : null}

        <div>
          <label className="block text-sm font-medium">
            Adresse e-mail
            <input
              type="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              autoComplete="email"
              aria-invalid={email.length > 0 && emailIssues.length > 0}
              className={fieldClass}
            />
          </label>
          <CriteriaList labels={EMAIL_CRITERIA} failures={emailIssues} active={email.length > 0} />
        </div>

        <div>
          <label className="block text-sm font-medium">
            Mot de passe
            <input
              type="password"
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              autoComplete="new-password"
              aria-invalid={password.length > 0 && passwordIssues.length > 0}
              className={fieldClass}
            />
          </label>
          <CriteriaList labels={PASSWORD_CRITERIA} failures={passwordIssues} active={password.length > 0} />
        </div>

        <button
          type="submit"
          disabled={pending || !ready}
          className="inline-flex min-h-12 w-full items-center justify-center rounded-full bg-pine-dark px-5 text-sm font-semibold text-paper hover:bg-pine disabled:opacity-60"
        >
          {pending ? "Création…" : "Créer mon compte"}
        </button>
        {notice ? (
          <p role="status" className="rounded-2xl bg-warn-bg px-4 py-3 text-sm text-warn">
            {notice}
          </p>
        ) : null}
      </form>
      <p className="mt-6 text-sm text-ink-soft">
        Déjà inscrit ?{" "}
        <Link to="/connexion" className="font-semibold text-pine-dark">
          Connexion
        </Link>
      </p>
    </section>
  )
}
