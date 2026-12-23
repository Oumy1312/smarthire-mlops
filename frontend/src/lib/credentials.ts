/** Même libellé que le backend : l'utilisateur voit exactement la règle qui bloque l'inscription. */

export const EMAIL_FORMAT = "Une adresse du type nom@domaine.fr"
export const EMAIL_LENGTH = "254 caractères au maximum"
export const PASSWORD_MIN = "Au moins 8 caractères"
export const PASSWORD_MAX = "72 caractères au maximum"
export const PASSWORD_LOWER = "Au moins une lettre minuscule"
export const PASSWORD_UPPER = "Au moins une lettre majuscule"
export const PASSWORD_DIGIT = "Au moins un chiffre"
export const PASSWORD_SPECIAL = "Au moins un caractère spécial (ni lettre, ni chiffre, ni espace)"

export const EMAIL_CRITERIA = [EMAIL_FORMAT, EMAIL_LENGTH]
export const PASSWORD_CRITERIA = [
  PASSWORD_MIN,
  PASSWORD_MAX,
  PASSWORD_LOWER,
  PASSWORD_UPPER,
  PASSWORD_DIGIT,
  PASSWORD_SPECIAL,
]

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export function emailFailures(value: string): string[] {
  const raw = value.trim()
  const failed: string[] = []
  if (raw.length === 0 || raw.length > 254) failed.push(EMAIL_LENGTH)
  if (!EMAIL_PATTERN.test(raw)) failed.push(EMAIL_FORMAT)
  return failed
}

function hasLower(value: string): boolean {
  return [...value].some((character) => character.toLowerCase() !== character.toUpperCase() && character === character.toLowerCase())
}

function hasUpper(value: string): boolean {
  return [...value].some((character) => character.toLowerCase() !== character.toUpperCase() && character === character.toUpperCase())
}

function isSpecial(character: string): boolean {
  return !/^[\p{L}\p{N}\s]$/u.test(character)
}

export function passwordFailures(password: string): string[] {
  const failed: string[] = []
  if (password.length < 8) failed.push(PASSWORD_MIN)
  if (password.length > 72 || new TextEncoder().encode(password).length > 72) failed.push(PASSWORD_MAX)
  if (!hasLower(password)) failed.push(PASSWORD_LOWER)
  if (!hasUpper(password)) failed.push(PASSWORD_UPPER)
  if (![...password].some((character) => /\d/u.test(character))) failed.push(PASSWORD_DIGIT)
  if (![...password].some(isSpecial)) failed.push(PASSWORD_SPECIAL)
  return failed
}
