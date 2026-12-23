import { api, TOKEN_KEY } from "./api"

export type ExperienceLevel = "debutant" | "intermediaire" | "confirme" | "senior"
export type JobStatus = "ouvert" | "cloture"
export type RequirementKind = "obligatoire" | "souhaitee"

export const EXPERIENCE_LABELS: Record<ExperienceLevel, string> = {
  debutant: "Débutant",
  intermediaire: "Intermédiaire",
  confirme: "Confirmé",
  senior: "Senior",
}

export type Requirement = {
  id: number
  label: string
  kind: RequirementKind
}

export type Job = {
  id: number
  title: string
  description: string
  experienceLevel: ExperienceLevel
  status: JobStatus
  companyName: string
  requirements: Requirement[]
  createdAt: string
  updatedAt: string
}

export type JobInput = {
  title: string
  description: string
  experienceLevel: ExperienceLevel
  requirements: { label: string; kind: RequirementKind }[]
  status?: JobStatus
}

type JobDto = {
  id: number
  title: string
  description: string
  experience_level: ExperienceLevel
  status: JobStatus
  company_name: string
  requirements: Requirement[]
  created_at: string
  updated_at: string
}

function mapJob(job: JobDto): Job {
  return {
    id: job.id,
    title: job.title,
    description: job.description,
    experienceLevel: job.experience_level,
    status: job.status,
    companyName: job.company_name,
    requirements: job.requirements,
    createdAt: job.created_at,
    updatedAt: job.updated_at,
  }
}

function toBody(input: JobInput, status?: JobStatus) {
  return {
    title: input.title,
    description: input.description,
    experience_level: input.experienceLevel,
    requirements: input.requirements,
    ...(status ? { status } : {}),
  }
}

export async function listOpenJobs(token: string) {
  const jobs = await api<JobDto[]>("/jobs", { token })
  return jobs.map(mapJob)
}

export async function listMyJobs(token: string) {
  const jobs = await api<JobDto[]>("/me/jobs", { token })
  return jobs.map(mapJob)
}

export async function createJob(token: string, input: JobInput) {
  const job = await api<JobDto>("/jobs", { method: "POST", token, body: toBody(input) })
  return mapJob(job)
}

export async function updateJob(token: string, jobId: number, input: JobInput, status: JobStatus) {
  const job = await api<JobDto>(`/jobs/${jobId}`, { method: "PUT", token, body: toBody(input, status) })
  return mapJob(job)
}

export function tokenOrThrow() {
  const token = localStorage.getItem(TOKEN_KEY)
  if (!token) throw new Error("Connexion requise.")
  return token
}
