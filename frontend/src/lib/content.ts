/** Textes français de la landing et des maquettes. L'interface reste en français. */

export type UserRole = "candidat" | "entreprise"

export type InfoBlock = {
  title: string
  text: string
}

export const brand = {
  name: "SmartHire",
  disclaimer: "Outil d'aide à la décision, pas une décision de recrutement.",
}

export const navLinks = [
  { href: "/#comment-ca-marche", label: "Comment ça marche" },
  { href: "/#entreprises", label: "Entreprises" },
  { href: "/#candidats", label: "Candidats" },
  { href: "/#confiance", label: "Confiance" },
]

export const hero = {
  eyebrow: "Aide à l'analyse des candidatures",
  title: "Lire les candidatures avec méthode. Décider reste humain.",
  text: "SmartHire aide les entreprises à examiner les CV et les candidats à préparer leur dossier, puis leur entretien. L'analyse éclaire le rapprochement. Elle ne recrute personne.",
  recruit: "Je recrute",
  seek: "Je cherche un emploi",
  exampleLabel: "Exemple illustratif",
  exampleJob: "Développeur fullstack",
  exampleNote: "Candidat anonymisé — aucun nom, âge, photo ou nationalité.",
  statuses: [
    {
      label: "React",
      status: "présente",
      detail: "Extrait : « interfaces React et TypeScript »",
    },
    {
      label: "PostgreSQL",
      status: "équivalente",
      detail: "Rapprochée d'une compétence voisine du CV",
    },
    {
      label: "Kubernetes",
      status: "non détectée",
      detail: "Non détectée dans le CV",
    },
  ],
}

export const howItWorks = {
  id: "comment-ca-marche",
  eyebrow: "Parcours",
  title: "Comment ça marche",
  intro:
    "Le même parcours pour l'entreprise et le candidat. Les CV en français et en anglais peuvent être analysés.",
  steps: [
    {
      index: "01",
      title: "Déposer",
      text: "L'entreprise publie un ou plusieurs postes. Le candidat dépose son CV au format PDF, pour postuler ou pour un test qui reste de son côté.",
    },
    {
      index: "02",
      title: "Analyser",
      text: "Compétences, expérience et formation sont rapprochées de l'offre. Une compétence non trouvée s'affiche « non détectée ».",
    },
    {
      index: "03",
      title: "Agir",
      text: "L'entreprise consulte le détail et le classement, puis peut accorder un entretien. Le candidat prépare alors des exemples de questions, sans score chiffré.",
    },
  ],
}

export const forCompanies: {
  id: string
  eyebrow: string
  title: string
  text: string
  features: InfoBlock[]
} = {
  id: "entreprises",
  eyebrow: "Espace entreprise",
  title: "Plusieurs postes, un regard clair sur chaque candidature",
  text: "Le score chiffré et le classement restent visibles uniquement par l'entreprise propriétaire du poste.",
  features: [
    {
      title: "Postes multiples",
      text: "Publiez plusieurs offres, avec un titre, une description, des compétences obligatoires et souhaitées, et un niveau d'expérience.",
    },
    {
      title: "Score par candidat",
      text: "Chaque candidature reçoit un score détaillé, relié aux extraits du CV qui l'expliquent. Le PDF transmis peut être ouvert. L'avertissement d'aide à la décision reste affiché.",
    },
    {
      title: "Top 10",
      text: "Pour chaque poste, retrouvez les dix CV les mieux rapprochés de l'offre, sans que ce classement ne décide à votre place.",
    },
    {
      title: "Entretien",
      text: "Préparez des questions à partir du CV et des compétences peu démontrées. Après votre accord, le candidat les voit pour se préparer. Aucune expérience n'est inventée, et aucun score ne lui est transmis.",
    },
  ],
}

export const forCandidates: {
  id: string
  eyebrow: string
  title: string
  text: string
  features: InfoBlock[]
} = {
  id: "candidats",
  eyebrow: "Espace candidat",
  title: "Postuler, ou tester son CV sans que l'entreprise le voie",
  text: "Le candidat ne voit jamais de score chiffré. Un test de compatibilité n'est jamais transmis à l'entreprise.",
  features: [
    {
      title: "Postuler",
      text: "Choisissez un poste ouvert, déposez votre CV PDF. La candidature est transmise à l'entreprise et analysée. Une seule candidature par poste, que vous pouvez retirer.",
    },
    {
      title: "Tester ma compatibilité",
      text: "Déposez votre CV pour un avis privé. Rien n'est envoyé à l'entreprise et aucun score n'apparaît.",
    },
    {
      title: "Un verdict, pas une note",
      text: "Vous lisez « CV adapté, vous pouvez postuler » ou « CV à modifier », avec les compétences exigées « non détectées » et des conseils pour clarifier le CV.",
    },
    {
      title: "Préparation d'entretien",
      text: "Les exemples de questions n'apparaissent qu'après votre candidature, et seulement si l'entreprise vous accorde un entretien.",
    },
  ],
}

export const trust = {
  id: "confiance",
  eyebrow: "Confiance",
  title: "Des limites explicites",
  items: [
    {
      title: "Aide à la décision",
      text: "SmartHire ne prend pas de décision de recrutement. Chaque score s'accompagne de la mention : « Outil d'aide à la décision, pas une décision de recrutement ». Les CV sont chiffrés au repos et conservés 24 mois, sauf suppression plus tôt.",
    },
    {
      title: "Données protégées",
      text: "Une entreprise n'accède qu'aux candidatures de ses propres postes. Un candidat n'accède qu'à ses propres données. La suppression est possible à la demande.",
    },
    {
      title: "Critères sensibles exclus",
      text: "Le nom, l'âge, le genre, la photo et la nationalité sont écartés du score et des questions d'entretien, avant l'analyse.",
    },
  ],
}

export const authCopy = {
  loginTitle: "Connexion",
  loginText: "Accédez à votre espace candidat ou entreprise.",
  registerTitle: "Inscription",
  registerText: "Créez un compte candidat ou un compte entreprise. Les deux espaces restent séparés.",
  roles: {
    candidat: {
      title: "Candidat",
      text: "Parcourir les postes, postuler, ou tester son CV en privé.",
    },
    entreprise: {
      title: "Entreprise",
      text: "Publier des postes, examiner les candidatures et accorder un entretien.",
    },
  },
}
