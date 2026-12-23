import { ForCandidates } from "../components/landing/ForCandidates"
import { ForCompanies } from "../components/landing/ForCompanies"
import { Hero } from "../components/landing/Hero"
import { HowItWorks } from "../components/landing/HowItWorks"
import { Trust } from "../components/landing/Trust"
import { ActionLink } from "../components/ui/ActionLink"
import { usePageTitle } from "../lib/usePageTitle"

/** Page d'accueil : accroche, parcours, deux espaces, confiance. */
export function LandingPage() {
  usePageTitle("Accueil")

  return (
    <>
      <Hero />
      <HowItWorks />
      <ForCompanies />
      <ForCandidates />
      <Trust />
      <section className="mx-auto w-full max-w-6xl px-4 pb-16 sm:px-6">
        <div className="rounded-xl border border-line bg-paper-2 px-6 py-10 sm:px-10">
          <h2 className="font-display text-3xl text-ink">Choisissez votre espace</h2>
          <p className="mt-3 max-w-xl text-ink-soft">
            Entreprise ou candidat, l'inscription prépare le bon parcours. La connexion reprendra le même compte.
          </p>
          <div className="mt-6 flex flex-col gap-3 sm:flex-row">
            <ActionLink to="/inscription">Inscription</ActionLink>
            <ActionLink to="/connexion" variant="ghost">
              Connexion
            </ActionLink>
          </div>
        </div>
      </section>
    </>
  )
}
