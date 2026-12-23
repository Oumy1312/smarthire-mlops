import { NavLink } from "react-router-dom"

const LINKS = [
  { to: "/candidat", label: "Offres" },
  { to: "/candidat/tests", label: "Tests privés" },
  { to: "/candidat/suivi", label: "Suivre mes candidatures" },
]

/** Trois pages distinctes : offres, tests privés, suivi des candidatures transmises. */
export function CandidateNav() {
  return (
    <nav aria-label="Espace candidat" className="flex flex-wrap gap-2">
      {LINKS.map((item) => (
        <NavLink
          key={item.to}
          to={item.to}
          end
          className={({ isActive }) =>
            `inline-flex min-h-10 items-center rounded-full px-4 text-sm font-semibold ${
              isActive ? "bg-pine-dark text-paper" : "bg-paper-2 text-ink ring-1 ring-line"
            }`
          }
        >
          {item.label}
        </NavLink>
      ))}
    </nav>
  )
}
