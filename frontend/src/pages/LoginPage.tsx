import { type FormEvent, useState } from "react"
import { Link, useNavigate, useSearchParams } from "react-router-dom"
import { ApiError } from "../lib/api"
import { useAuth } from "../lib/auth"
import { authCopy, type UserRole } from "../lib/content"
import { usePageTitle } from "../lib/usePageTitle"

const fieldClass = "mt-2 w-full rounded-lg border border-line bg-paper px-4 py-3"

function destination(role: UserRole, next: string | null) {
  if (role === "entreprise" && (next === "/entreprise" || next?.startsWith("/entreprise/"))) return next
  if (role === "candidat" && (next === "/candidat" || next === "/candidat/tests" || next === "/candidat/suivi")) return next
  return role === "entreprise" ? "/entreprise" : "/candidat"
}

/** Connexion. Les critères d'e-mail et de mot de passe restent sur l'inscription. */
export function LoginPage() {
  usePageTitle("Connexion")
  const navigate = useNavigate()
  const { login } = useAuth()
  const [params] = useSearchParams()
  const [email, setEmail] = useState(() => params.get("email") ?? "")
  const [password, setPassword] = useState("")
  const [notice, setNotice] = useState("")
  const [pending, setPending] = useState(false)
  const accountCreated = params.get("cree") === "1"

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setPending(true)
    setNotice("")
    try {
      const session = await login(email, password)
      navigate(destination(session.role, params.get("next")))
    } catch (error) {
      setNotice(error instanceof ApiError ? error.message : "Connexion impossible.")
    } finally {
      setPending(false)
    }
  }

  return (
    <section className="mx-auto w-full max-w-md px-4 py-14 sm:px-6">
      <h1 className="font-display text-4xl text-ink">{authCopy.loginTitle}</h1>
      <p className="mt-3 text-ink-soft">{authCopy.loginText}</p>
      {accountCreated ? (
        <p role="status" className="mt-4 rounded-2xl bg-moss px-4 py-3 text-sm text-pine-dark">
          Votre compte est créé. Connectez-vous avec l'e-mail et le mot de passe que vous venez de choisir.
        </p>
      ) : null}
      <form onSubmit={onSubmit} className="mt-8 space-y-4 rounded-xl bg-paper-2 p-6 ring-1 ring-line">
        <div>
          <label className="block text-sm font-medium">
            Adresse e-mail
            <input
              type="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              autoComplete="email"
              className={fieldClass}
            />
          </label>
        </div>
        <div>
          <label className="block text-sm font-medium">
            Mot de passe
            <input
              type="password"
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              autoComplete="current-password"
              className={fieldClass}
            />
          </label>
        </div>
        <button
          type="submit"
          disabled={pending}
          className="inline-flex min-h-12 w-full items-center justify-center rounded-full bg-pine-dark px-5 text-sm font-semibold text-paper hover:bg-pine disabled:opacity-60"
        >
          {pending ? "Connexion…" : "Se connecter"}
        </button>
        {notice ? (
          <p role="status" className="rounded-2xl bg-warn-bg px-4 py-3 text-sm text-warn">
            {notice}
          </p>
        ) : null}
      </form>
      <p className="mt-6 text-sm text-ink-soft">
        Pas encore de compte ?{" "}
        <Link to="/inscription" className="font-semibold text-pine-dark">
          Inscription
        </Link>
      </p>
    </section>
  )
}
