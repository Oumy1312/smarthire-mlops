import { BrowserRouter, Route, Routes } from "react-router-dom"
import { SiteLayout } from "../components/layout/SiteLayout"
import { CandidateSpacePage } from "../pages/candidate/CandidateSpacePage"
import { CandidateTestsPage } from "../pages/candidate/CandidateTestsPage"
import { CandidateTrackingPage } from "../pages/candidate/CandidateTrackingPage"
import { ApplicationsPage } from "../pages/company/ApplicationsPage"
import { CompanySpacePage } from "../pages/company/CompanySpacePage"
import { LandingPage } from "../pages/LandingPage"
import { LoginPage } from "../pages/LoginPage"
import { RegisterPage } from "../pages/RegisterPage"

/** Landing, comptes, espaces candidat et entreprise, classement des candidatures. */
export function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<SiteLayout />}>
          <Route path="/" element={<LandingPage />} />
          <Route path="/connexion" element={<LoginPage />} />
          <Route path="/inscription" element={<RegisterPage />} />
          <Route path="/entreprise" element={<CompanySpacePage />} />
          <Route path="/entreprise/postes/:jobId" element={<ApplicationsPage />} />
          <Route path="/candidat" element={<CandidateSpacePage />} />
          <Route path="/candidat/tests" element={<CandidateTestsPage />} />
          <Route path="/candidat/suivi" element={<CandidateTrackingPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
