import { useState } from "react"
import { Link } from "react-router-dom"
import { useAuth } from "../../lib/auth"
import { brand, navLinks } from "../../lib/content"
import { ActionLink } from "../ui/ActionLink"

/** Navigation commune : ancrages de la landing, inscription et connexion. */
export function Header() {
  const [open, setOpen] = useState(false)
  const { user, logout } = useAuth()
  const space = user?.role === "entreprise" ? "/entreprise" : "/candidat"

  function closeMenu() {
    setOpen(false)
  }

  return (
    <header className="sticky top-0 z-20 border-b border-line bg-paper-2/95 backdrop-blur">
      <div className="mx-auto flex w-full max-w-6xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
        <Link to="/" className="flex items-center gap-2.5 text-lg font-semibold tracking-tight text-pine-dark" onClick={closeMenu}>
          <span className="grid h-8 w-8 place-items-center rounded-md bg-pine-dark text-sm font-semibold text-paper" aria-hidden>
            S
          </span>
          {brand.name}
        </Link>

        <nav className="hidden items-center gap-6 text-sm text-ink-soft lg:flex" aria-label="Sections">
          {navLinks.map((link) => (
            <Link key={link.href} to={link.href} className="hover:text-ink">
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="hidden items-center gap-2 lg:flex">
          {user ? (
            <>
              <ActionLink to={space} variant="ghost" className="min-h-10 px-4">
                Mon espace
              </ActionLink>
              <button
                type="button"
                onClick={logout}
                className="inline-flex min-h-10 items-center justify-center rounded-full bg-pine-dark px-4 text-sm font-semibold text-paper"
              >
                Déconnexion
              </button>
            </>
          ) : (
            <>
              <ActionLink to="/connexion" variant="ghost" className="min-h-10 px-4">
                Connexion
              </ActionLink>
              <ActionLink to="/inscription" className="min-h-10 px-4">
                Inscription
              </ActionLink>
            </>
          )}
        </div>

        <button
          type="button"
          className="grid h-11 w-11 place-items-center rounded-full ring-1 ring-line lg:hidden"
          aria-expanded={open}
          aria-controls="menu-mobile"
          onClick={() => setOpen((value) => !value)}
        >
          <span className="sr-only">{open ? "Fermer le menu" : "Ouvrir le menu"}</span>
          <span className="flex w-4 flex-col gap-1" aria-hidden>
            <span className="h-0.5 bg-ink" />
            <span className="h-0.5 bg-ink" />
            <span className="h-0.5 bg-ink" />
          </span>
        </button>
      </div>

      {open ? (
        <div id="menu-mobile" className="border-t border-line px-4 py-4 lg:hidden">
          <nav className="flex flex-col gap-3 text-sm" aria-label="Sections">
            {navLinks.map((link) => (
              <Link key={link.href} to={link.href} onClick={closeMenu} className="py-1">
                {link.label}
              </Link>
            ))}
          </nav>
          <div className="mt-4 flex flex-col gap-2">
            {user ? (
              <>
                <ActionLink to={space} variant="ghost" className="w-full">
                  Mon espace
                </ActionLink>
                <button
                  type="button"
                  onClick={() => {
                    logout()
                    closeMenu()
                  }}
                  className="inline-flex min-h-12 w-full items-center justify-center rounded-full bg-pine-dark px-5 text-sm font-semibold text-paper"
                >
                  Déconnexion
                </button>
              </>
            ) : (
              <>
                <ActionLink to="/connexion" variant="ghost" className="w-full">
                  Connexion
                </ActionLink>
                <ActionLink to="/inscription" className="w-full">
                  Inscription
                </ActionLink>
              </>
            )}
          </div>
        </div>
      ) : null}
    </header>
  )
}
