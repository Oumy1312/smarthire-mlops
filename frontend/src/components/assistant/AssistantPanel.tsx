import { useState } from "react"
import { askAssistant } from "../../lib/analysis"
import { tokenOrThrow } from "../../lib/jobs"

/** Panneau d'aide ancré dans une fiche ou un test. Les suggestions évitent une question vide. */
export function AssistantPanel({
  applicationId,
  checkId,
  suggestions,
}: {
  applicationId?: number
  checkId?: number
  suggestions: string[]
}) {
  const [message, setMessage] = useState("")
  const [reply, setReply] = useState("")
  const [pending, setPending] = useState(false)
  const [error, setError] = useState("")

  async function ask(text: string) {
    const cleaned = text.trim()
    if (cleaned.length < 2) return
    setPending(true)
    setError("")
    try {
      const result = await askAssistant(tokenOrThrow(), cleaned, { applicationId, checkId })
      setReply(result.reply)
      setMessage(cleaned)
    } catch (caught: unknown) {
      setError(caught instanceof Error ? caught.message : "L'assistant n'a pas répondu.")
    } finally {
      setPending(false)
    }
  }

  return (
    <div className="mt-6 rounded-xl bg-paper px-4 py-4 ring-1 ring-line">
      <h3 className="font-semibold">Assistant</h3>
      <p className="mt-1 text-sm text-ink-soft">
        {applicationId
          ? "Les réponses viennent de cette fiche. Elles n'embauchent personne."
          : "Les réponses viennent de ce test. Aucun score n'est affiché."}
      </p>
      <div className="mt-3 flex flex-wrap gap-2">
        {suggestions.map((suggestion) => (
          <button
            key={suggestion}
            type="button"
            disabled={pending}
            onClick={() => void ask(suggestion)}
            className="rounded-full px-3 py-1 text-sm font-semibold ring-1 ring-line disabled:opacity-60"
          >
            {suggestion}
          </button>
        ))}
      </div>
      <form
        className="mt-3 flex flex-col gap-2 sm:flex-row"
        onSubmit={(event) => {
          event.preventDefault()
          void ask(message)
        }}
      >
        <input
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          maxLength={400}
          placeholder="Votre question"
          className="w-full rounded-lg border border-line bg-paper-2 px-4 py-2 text-sm"
        />
        <button
          type="submit"
          disabled={pending || message.trim().length < 2}
          className="rounded-full bg-pine-dark px-4 py-2 text-sm font-semibold text-paper disabled:opacity-60"
        >
          {pending ? "Réponse…" : "Demander"}
        </button>
      </form>
      {error ? <p className="mt-3 text-sm text-warn">{error}</p> : null}
      {reply ? <p className="mt-3 whitespace-pre-line text-sm text-ink">{reply}</p> : null}
    </div>
  )
}
