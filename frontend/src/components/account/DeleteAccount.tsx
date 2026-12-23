import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { deleteAccount } from "../../lib/analysis"
import { useAuth } from "../../lib/auth"
import { tokenOrThrow } from "../../lib/jobs"

/** Suppression réelle du compte, en deux temps pour éviter le clic accidentel. */
export function DeleteAccount() {
  const { logout } = useAuth()
  const navigate = useNavigate()
  const [confirming, setConfirming] = useState(false)
  const [error, setError] = useState("")

  async function remove() {
    setError("")
    try {
      await deleteAccount(tokenOrThrow())
      logout()
      navigate("/", { replace: true })
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : "La suppression a échoué.")
    }
  }

  return (
    <div className="mt-10 rounded-xl border border-dashed border-line px-6 py-5">
      <h2 className="font-display text-2xl">Supprimer le compte</h2>
      <p className="mt-2 max-w-2xl text-sm text-ink-soft">
        La suppression efface le compte, les CV déposés et les candidatures ou tests liés. Elle est définitive.
      </p>
      {error ? <p className="mt-3 text-sm text-warn">{error}</p> : null}
      <div className="mt-4">
        {confirming ? (
          <button type="button" onClick={() => void remove()} className="rounded-full bg-clay px-4 py-2 text-sm font-semibold text-paper">
            Confirmer la suppression
          </button>
        ) : (
          <button type="button" onClick={() => setConfirming(true)} className="rounded-full px-4 py-2 text-sm font-semibold ring-1 ring-line">
            Supprimer mon compte
          </button>
        )}
      </div>
    </div>
  )
}
