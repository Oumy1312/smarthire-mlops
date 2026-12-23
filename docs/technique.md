# SmartHire — fonctionnement technique

SmartHire aide à lire un CV face à une offre. Le score et le classement ne sont visibles que par l'entreprise qui a publié le poste. Le candidat ne reçoit jamais de note. Un test de compatibilité n'est pas une candidature : il reste dans son historique.

Mention affichée avec chaque score : « Outil d'aide à la décision, pas une décision de recrutement ».

## Pipeline

1. **PDF.** `pdfplumber` extrait le texte. En dessous de 40 caractères, `pytesseract` tente un OCR si le binaire Tesseract est installé. La langue est estimée avec `langdetect` (français par défaut, anglais accepté).
2. **Sections.** Les titres Compétences, Expérience, Formation et Certifications découpent le texte.
3. **Anonymisation.** Avant le score et les questions, le nom du compte, l'e-mail, le téléphone, l'âge isolé, la nationalité, le genre et la mention d'une photo sont retirés. « 5 ans de développement » est conservé : c'est une durée d'expérience, pas un âge.
4. **Extraction.** Des règles repèrent le dictionnaire. `PhraseMatcher` (modèle spaCy vide, sans modèle linguistique à télécharger) s'ajoute dès que spaCy est installé et couvre les mêmes libellés. Les alias ramènent JS à JavaScript, k8s à Kubernetes. `rapidfuzz` rapproche une graphie très proche (seuil 94).
5. **Rapprochement.** Trois statuts seulement :
   - présente : égalité après normalisation ;
   - équivalente : compétence voisine du dictionnaire (SQL pour PostgreSQL) ou cosinus supérieur à 0,75, points de 0,5 à 0,8 ;
   - non détectée : le reste, 0 point. Le mot « absente » n'est pas utilisé.
6. **Score.** Poids par défaut : techniques 45 %, expérience 20 %, formation et certifications 15 %, transversales 10 %, similarité CV–offre 10 %. L'entreprise peut les remplacer, à condition qu'ils totalisent 100 %. Le changement vaut pour les analyses suivantes. Dans un bloc de compétences, une obligatoire compte double par rapport à une souhaitée. Un bloc sans compétence dans l'offre n'est pas pénalisé : son poids est redistribué. Le verdict « CV adapté, vous pouvez postuler » exige un score supérieur à 0,60 et aucune obligatoire non détectée. Sinon : « CV à modifier ».
7. **Explicabilité.** Chaque compétence retenue pointe vers la phrase du CV qui l'a validée. Les questions d'entretien partent de ces écarts ou d'un extrait réel du parcours. Elles n'inventent pas d'expérience et restent éditables. Une question qui réintroduit l'identité, l'âge, le genre, la photo ou la nationalité est refusée.

L'encodage par défaut est lexical et déterministe (`SMART_HIRE_EMBEDDER=hash`). `SMART_HIRE_EMBEDDER=minilm` charge `paraphrase-multilingual-MiniLM-L12-v2` si `sentence-transformers` est installé. `SMART_HIRE_LLM_URL` peut reformuler les questions déjà rédigées ; sans cette adresse, les règles restent seules. Les tests injectent un encodeur pour le statut « équivalente », sans télécharger le modèle.

Les dates et les compétences extraites sont enregistrées avec le CV. Le rapport chiffré est dans [evaluation.md](evaluation.md).

## Données et droits

Une candidature est unique par couple candidat / poste. Le candidat peut la retirer. `DELETE /me` efface le compte, les PDF, les candidatures ou les postes selon le rôle. Au démarrage, les CV, candidatures et tests de plus de 24 mois (`SMART_HIRE_RETENTION_DAYS`, 730 par défaut) sont effacés. Les PDF nouveaux sont chiffrés au repos ; un fichier déjà en clair reste lisible. Le consentement à l'analyse automatisée est obligatoire avant un dépôt.

Les questions d'entretien restent chez l'entreprise tant qu'elle n'a pas accordé l'entretien. Après `POST /applications/{id}/interview`, le candidat les voit pour se préparer, toujours sans score.

L'entreprise ne reçoit que les candidatures de ses postes. Elle ne voit pas les tests de compatibilité. Sur une candidature, elle peut ouvrir le PDF transmis, en plus des extraits qui expliquent le score.

## API ajoutée

- `POST /jobs/{id}/applications` et `POST /jobs/{id}/check` : formulaire `cv` (PDF, 5 Mo) et `consent=true`
- `GET /jobs/{id}/applications`, `GET /jobs/{id}/top10`, `GET /jobs/{id}/ranking.pdf`
- `GET /applications/{id}`, `GET /applications/{id}/cv`, `GET /applications/{id}/sheet.pdf`, `GET` et `PUT /applications/{id}/questions/{questionId}`
- `PUT /auth/me/company`, `PUT /auth/me/weights`
- `POST /assistant` : fiche pour l'entreprise du poste, test privé pour le candidat. Aucune décision de recrutement. Le candidat ne reçoit pas de score.
- `POST /applications/{id}/interview`, `GET /applications/{id}/preparation` (candidat, seulement après accord)
- `DELETE /applications/{id}`, `GET /me/history`, `DELETE /me`

SQLite est le stockage de développement. `DATABASE_URL` peut pointer vers PostgreSQL (`psycopg`) en production.
