# SmartHire · Déploiement Azure

[API de démonstration](https://smarthire-mlops-oumy1312.azurewebsites.net/docs) · [Guide du TP](docs/mlops.md) · [Rapport PDF](docs/SmartHire-TP-Azure.pdf) · [Exécutions GitHub](https://github.com/Oumy1312/smarthire-mlops/actions)

Le service Azure expose la prédiction à partir de six valeurs numériques. Le projet complet avec les comptes et les CV se lance localement.

Plateforme d'aide au rapprochement entre entreprises et candidats. L'analyse éclaire la lecture des CV et des offres. Elle ne prend pas de décision de recrutement.

Chaque score affiché à l'entreprise porte la mention : « Outil d'aide à la décision, pas une décision de recrutement ». Le candidat ne voit pas de note. Un test de compatibilité n'est jamais transmis à l'entreprise.

Le détail du pipeline est dans [docs/technique.md](docs/technique.md). Le manuel d'utilisation est dans [docs/manuel.md](docs/manuel.md). L'évaluation du moteur est dans [docs/evaluation.md](docs/evaluation.md).

## Prérequis

- Python 3.11 ou plus récent
- Node.js 22
- Un navigateur sur la même machine

Aucun fichier `.env` n'est requis. La base SQLite et les CV déposés sont créés au premier lancement. Les comptes se créent dans l'interface : le dépôt ne contient pas de données de démonstration.

## Lancer avec Docker

Depuis la racine du dépôt, avec Docker installé :

```bash
docker compose up --build
```

Ouvrir [http://127.0.0.1:8080](http://127.0.0.1:8080). L'image installe Tesseract. Les CV et la base restent dans le volume `hiredata`.

## Lancer en local

Deux terminaux, depuis la racine du dépôt.

Windows :

```bat
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

macOS ou Linux :

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Puis, dans l'autre terminal :

```bash
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173
```

Ouvrir [http://127.0.0.1:5173](http://127.0.0.1:5173). L'interface appelle l'API via `/api`, qui est transmis à `http://127.0.0.1:8000`.

## Valider l'application complète sur un seul port

Depuis la racine du dépôt, avec les dépendances backend installées et l'environnement Python activé :

```bash
cd frontend
npm ci
npm run build
cd ../backend
python -m uvicorn app.web:app --host 127.0.0.1 --port 8080
```

Ouvrir [l'interface](http://127.0.0.1:8080), une [page React directe](http://127.0.0.1:8080/connexion) ou [Swagger](http://127.0.0.1:8080/docs).
Le frontend utilise `/api` sur la même origine. Les URL historiques `/health`, `/predict` et `/metrics` restent accessibles. `/predict` nécessite toujours le modèle entraîné `backend/model.joblib`.

Pour le futur paquet Azure, inclure le backend complet, le modèle et le build React. Par défaut, le serveur lit `frontend/dist` à côté de `backend` ; définir `FRONTEND_DIST` si le build est empaqueté ailleurs. Configurer `DATABASE_URL` et `DATA_DIR` pour conserver la base et les CV entre redémarrages, ainsi qu'un `JWT_SECRET` stable via la configuration de l'hébergeur. Ce mode ne remplace ni le lancement de développement ni le déploiement actuel de `app.inference:app`.

## Options

La similarité est lexicale par défaut. Pour le modèle multilingue MiniLM, installer les paquets facultatifs puis lancer l'API avec la variable correspondante :

```bash
pip install -r requirements-optional.txt
set SMART_HIRE_EMBEDDER=minilm
```

Sous macOS ou Linux, remplacer `set` par `export`. spaCy, dans le même fichier, n'est pas nécessaire : les règles du dictionnaire suffisent.

L'OCR de secours demande le binaire [Tesseract](https://github.com/tesseract-ocr/tesseract), avec le paquet de langue français. Sans lui, seuls les PDF qui contiennent déjà du texte sont lus.

Avant un déploiement partagé, remplacer `JWT_SECRET`. En local, la valeur par défaut du code suffit. `DATABASE_URL` et `DATA_DIR` peuvent aussi être définies ; sinon la base est `backend/smarthire.db` et les CV vont dans `backend/data`. Pour PostgreSQL, utiliser une URL `postgresql+psycopg://...`.

## Comptes, CV et postes

- L'e-mail doit avoir la forme `nom@domaine.fr` et compter au plus 254 caractères.
- Le mot de passe contient 8 à 72 caractères, une minuscule, une majuscule, un chiffre et un caractère spécial.
- Après l'inscription, la personne revient sur la connexion. Le compte n'est pas ouvert automatiquement.
- Une entreprise publie, modifie et clôture ses postes, puis consulte le classement, la fiche (extraits du CV) et les questions d'entretien, qu'elle peut reformuler.
- Un candidat dépose un PDF pour postuler ou pour un test privé. Le consentement à l'analyse automatisée est requis. Il peut retirer une candidature et supprimer son compte.

## Tests backend

Windows : `.venv\Scripts\python -m pytest`. macOS ou Linux : `.venv/bin/python -m pytest`, depuis `backend`.

Les tests couvrent les critères de compte, l'extraction (précision, rappel, F1), les trois statuts de rapprochement, le verdict, l'isolation des scores et la suppression des données.

[TP intégrateur Azure, MLflow et JMeter](docs/mlops.md)
