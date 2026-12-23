import { Link } from "react-router-dom"
import { brand } from "../../lib/content"

/** Pied de page : rappel que l'outil n'est pas une décision de recrutement. */
export function Footer() {
  return (
    <footer className="border-t border-line bg-paper-2">
      <div className="mx-auto flex w-full max-w-6xl flex-col gap-4 px-4 py-8 text-sm text-ink-soft sm:px-6">
        <p className="max-w-3xl border-l-2 border-pine pl-4 text-ink-soft">{brand.disclaimer}</p>
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <p>
            {brand.name} rapproche les CV et les offres. La décision reste humaine.
          </p>
          <div className="flex gap-4">
            <Link to="/inscription" className="font-medium text-ink hover:text-pine-dark">
              Inscription
            </Link>
            <Link to="/connexion" className="font-medium text-ink hover:text-pine-dark">
              Connexion
            </Link>
          </div>
        </div>
      </div>
    </footer>
  )
}
