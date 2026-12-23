import { api, apiForm, ApiError } from "./api"

export const CONSENT_LABEL =
  "J'accepte l'analyse automatisée de ce CV. Le résultat est une aide, pas une décision de recrutement. Les données sont conservées 24 mois, sauf suppression plus tôt."

export type ApplyResult = {
  id: number
  job_title: string
  company_name: string
  created_at: string
  transmitted: boolean
  message: string
}

export type CheckResult = {
  id: number
  job_id: number
  job_title: string
  company_name: string
  verdict: string
  undetected_skills: string[]
  findings?: { label: string; status_label: string; excerpt: string }[]
  recommendations: string[]
  created_at: string
  transmitted: boolean
  message: string
}

export type History = {
  role: "candidat" | "entreprise"
  applications: {
    id: number
    job_id: number
    job_title: string
    company_name: string
    created_at: string
    transmitted: boolean
    interview_granted: boolean
    questions: QuestionRow[]
  }[]
  checks: CheckResult[]
  jobs: { id: number; title: string; status: string; applications_count: number }[]
}

export type MatchRow = {
  label: string
  kind: string
  bucket: string
  status: string
  status_label: string
  points: number
  excerpt: string
}

export type QuestionRow = { id: number; text: string; basis: string; category?: string; justification?: string }

export type ScoreWeights = {
  technical: number
  experience: number
  education: number
  soft: number
  semantic: number
}

export type CompanyList = {
  warning: string
  weights: Record<string, number>
  threshold: number
  embedder: string
  applications: {
    id: number
    rank: number
    candidate_name: string
    candidate_email: string
    score: number
    verdict: string
    interview_granted: boolean
    created_at: string
  }[]
}

export type ApplicationSheet = {
  warning: string
  weights: Record<string, number>
  threshold: number
  embedder: string
  application: {
    id: number
    candidate_name: string
    candidate_email: string
    score: number
    verdict: string
    created_at: string
    subscores: Record<string, number | null>
    effective_weights: Record<string, number>
    matches: MatchRow[]
    criteria: MatchRow[]
    questions: QuestionRow[]
    recommendations: string[]
    interview_granted: boolean
  }
}

export const WEIGHT_LABELS: Record<string, string> = {
  technical: "Compétences techniques",
  experience: "Expérience",
  education: "Formation et certifications",
  soft: "Compétences transversales",
  semantic: "Similarité CV / offre",
}

function withCv(file: File): FormData {
  const form = new FormData()
  form.append("consent", "true")
  form.append("cv", file)
  return form
}

export function applyToJob(token: string, jobId: number, file: File) {
  return apiForm<ApplyResult>(`/jobs/${jobId}/applications`, withCv(file), token)
}

export function checkJob(token: string, jobId: number, file: File) {
  return apiForm<CheckResult>(`/jobs/${jobId}/check`, withCv(file), token)
}

export function loadHistory(token: string) {
  return api<History>("/me/history", { token })
}

export function withdrawApplication(token: string, applicationId: number) {
  return api<void>(`/applications/${applicationId}`, { method: "DELETE", token })
}

export function deleteAccount(token: string) {
  return api<void>("/me", { method: "DELETE", token })
}

export function listApplications(token: string, jobId: number) {
  return api<CompanyList>(`/jobs/${jobId}/applications`, { token })
}

export function loadApplication(token: string, applicationId: number) {
  return api<ApplicationSheet>(`/applications/${applicationId}`, { token })
}

export function grantInterview(token: string, applicationId: number) {
  return api<{ interview_granted: boolean; message: string; questions: QuestionRow[] }>(`/applications/${applicationId}/interview`, {
    method: "POST",
    token,
  })
}

export function saveQuestion(token: string, applicationId: number, questionId: number, text: string) {
  return api<QuestionRow>(`/applications/${applicationId}/questions/${questionId}`, {
    method: "PUT",
    token,
    body: { text },
  })
}

export async function openCandidateCv(token: string, applicationId: number) {
  let response: Response
  try {
    response = await fetch(`/api/applications/${applicationId}/cv`, {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
    })
  } catch {
    throw new ApiError(0, "Le serveur est injoignable. Démarrez le backend puis réessayez.")
  }
  if (!response.ok) throw new ApiError(response.status, "Le CV n'a pas pu être ouvert.")
  const blob = await response.blob()
  return URL.createObjectURL(new Blob([blob], { type: "application/pdf" }))
}

export function askAssistant(
  token: string,
  message: string,
  target: { applicationId?: number; checkId?: number },
) {
  return api<{ reply: string }>("/assistant", {
    method: "POST",
    token,
    body: {
      message,
      application_id: target.applicationId ?? null,
      check_id: target.checkId ?? null,
    },
  })
}

export function saveWeights(token: string, weights: ScoreWeights) {
  return api<ScoreWeights>("/auth/me/weights", { method: "PUT", token, body: weights })
}

export function saveCompanyDescription(token: string, description: string) {
  return api<{ company_description: string | null }>("/auth/me/company", { method: "PUT", token, body: { description } })
}

export async function downloadSheet(token: string, applicationId: number) {
  await downloadPdf(`/api/applications/${applicationId}/sheet.pdf`, token, "fiche-candidat.pdf", "La fiche n'a pas pu être exportée.")
}

async function downloadPdf(path: string, token: string, filename: string, failure: string) {
  let response: Response
  try {
    response = await fetch(path, { headers: { Authorization: `Bearer ${token}` }, cache: "no-store" })
  } catch {
    throw new ApiError(0, "Le serveur est injoignable. Démarrez le backend puis réessayez.")
  }
  if (!response.ok) throw new ApiError(response.status, failure)
  const blob = await response.blob()
  const url = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
}

export async function downloadRanking(token: string, jobId: number) {
  await downloadPdf(`/api/jobs/${jobId}/ranking.pdf`, token, "classement.pdf", "L'export n'a pas pu être préparé.")
}

export function scorePercent(score: number) {
  return `${(score * 100).toFixed(1)} / 100`
}
