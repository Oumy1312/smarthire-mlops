type CriteriaListProps = {
  labels: string[]
  failures: string[]
  active: boolean
}

/** Affiche chaque critère, puis le marque dès que la saisie a commencé. */
export function CriteriaList({ labels, failures, active }: CriteriaListProps) {
  return (
    <ul className="mt-3 space-y-1 text-sm">
      {labels.map((label) => {
        const met = active && !failures.includes(label)
        const missed = active && failures.includes(label)
        const tone = met ? "text-pine-dark" : missed ? "text-clay-dark" : "text-ink-soft"
        const mark = met ? "✓" : missed ? "○" : "•"
        return (
          <li key={label} className={tone}>
            <span aria-hidden>{mark} </span>
            {label}
          </li>
        )
      })}
    </ul>
  )
}
