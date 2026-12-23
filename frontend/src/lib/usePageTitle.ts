import { useEffect } from "react"

/** Met à jour l'onglet du navigateur pour chaque écran. */
export function usePageTitle(title: string) {
  useEffect(() => {
    document.title = `${title} — SmartHire`
  }, [title])
}
