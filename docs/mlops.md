# SmartHire et le TP intégrateur Azure

Le service de démonstration expose uniquement le verdict de compatibilité. Le frontend et la gestion des CV restent dans l’application locale. Le modèle apprend à reproduire la règle de SmartHire sur 9 375 combinaisons synthétiques de cinq sous-scores et du nombre de compétences obligatoires manquantes. Il faut dépasser 0,60 et ne manquer aucune compétence obligatoire. Les mesures indiquent la fidélité à cette règle. Elles ne permettent pas de conclure à la qualité ou à l’équité d’un recrutement réel.

## Démonstration locale sous PowerShell

Depuis la racine du dépôt, avec l’environnement Python du backend actif, exécuter les commandes suivantes.

~~~powershell
cd backend
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m app.ml.train
python -m uvicorn app.inference:app --port 8000
~~~

Dans un deuxième terminal, ouvrir http://127.0.0.1:8000/docs et essayer POST /predict avec ce profil.

~~~json
{"technical":0.82,"experience":0.7,"education":0.8,"soft":0.6,"semantic":0.55,"missing_required":0}
~~~

Passer missing_required à 1 pour tester le second verdict. Examiner /metrics après chaque essai. Depuis backend, lancer aussi la commande suivante pour comparer les expériences.

~~~powershell
mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000
~~~

Depuis la racine, choisir un fichier de résultats neuf à chaque essai.

~~~powershell
$env:SMART_HIRE_JTL = "charge-$(Get-Date -Format yyyyMMddHHmmss).jtl"
C:/jmeter/apache-jmeter-5.6.3/bin/jmeter.bat -n -t performance/test.jmx -l $env:SMART_HIRE_JTL
python performance/check_results.py
docker compose -p smarthiretp -f monitoring/docker-compose.yml up -d
~~~

Vérifier la cible dans http://localhost:9090/targets puis le tableau SmartHire sur http://localhost:3000. Pour Azure, remplacer la cible locale dans monitoring/prometheus.yml par le nom DNS réel avec le schéma HTTPS et conserver le nom du job pour les requêtes Grafana.

## Mesures du 23 décembre 2026

| Contrôle local | Observation |
|---|---|
| Ruff et Black sur le périmètre MLOps | Réussite |
| Pytest backend | 39 réussites et un avertissement |
| Régression logistique | Accuracy 0,9973 et F1 macro 0,9931 |
| Forêt aléatoire | Accuracy 0,9829 et F1 macro 0,9558 |
| JMeter sur API locale préchauffée | 20 utilisateurs, 10 répétitions, montée en 5 s, 200 succès, P95 de 7 ms |
| Compteur de prédictions | 200 pour la classe 1 |
| Seuil P95 abaissé à 1 ms sur le même fichier | Rejet vérifié avec code de sortie 1 |

Le partage stratifié réserve 20 % à la sélection du modèle. Il manque un jeu indépendant pour estimer la généralisation. Le pipeline exige un F1 macro de 0,90, au maximum 1 % d’erreurs et un P95 de 500 ms au plus.

## Passage sur GitHub et Azure

Le workflow ci-cd.yml démarre sur main ou master ou par lancement manuel. Le serveur SonarQube doit être accessible au runner. Définir SONAR_TOKEN et SONAR_HOST_URL dans les secrets GitHub. Le Quality Gate précède l’entraînement MLflow. Le modèle validé passe au test JMeter puis au paquet de déploiement.

Prévoir une Web App Linux Python 3.11 avec SCM_DO_BUILD_DURING_DEPLOYMENT=true. Configurer la fédération OIDC pour le dépôt et la branche de déploiement, avec un rôle de publication limité à cette application. Définir les secrets AZURE_CLIENT_ID, AZURE_TENANT_ID et AZURE_SUBSCRIPTION_ID et les variables AZURE_WEBAPP_NAME et AZURE_WEBAPP_URL (URL HTTPS sans barre finale). Sans ces variables le déploiement est ignoré.

## Expériences restant à documenter

Sur une branche de démonstration isolée, exécuter séparément les essais du chapitre 16 et rétablir le code entre deux essais. Pour chaque essai conserver le commit, le lien du job, son résultat et la version déployée avant et après.

- Introduire successivement un import inutilisé, un défaut de formatage et une assertion fausse pour observer Ruff, Black et Pytest.
- Tester un Quality Gate en échec puis SMART_HIRE_MIN_F1=1.01 dans le job training et SMART_HIRE_MAX_P95_MS=1 dans performance.
- Rétablir les seuils, vérifier le déploiement et les trois routes, puis modifier le nombre d’arbres et comparer les runs MLflow.
- Sur la Web App de démonstration, vérifier les courbes sous charge et la détection d’une interruption contrôlée, puis confirmer le retour au vert.

Aucune exécution GitHub, SonarQube, Azure ou Grafana n’est attestée par les mesures locales ci-dessus.
