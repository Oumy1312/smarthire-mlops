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
$env:GRAFANA_PASSWORD = [guid]::NewGuid().ToString("N")
$env:PROM_CONFIG = "./prometheus.azure.yml"
docker compose -p smarthiretp -f monitoring/docker-compose.yml up -d
~~~

Vérifier la cible dans http://localhost:9090/targets puis le tableau SmartHire sur http://localhost:3000. Le compte Grafana est `admin`. Le mot de passe est celui choisi au premier lancement du volume. Pour la variante locale, utiliser `./prometheus.yml` et une API accessible depuis Docker sur le port 8000.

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

Le [premier pipeline](https://github.com/Oumy1312/smarthire-mlops/actions/runs/51340738425) s’est arrêté à SonarQube. Le [deuxième](https://github.com/Oumy1312/smarthire-mlops/actions/runs/51341463190) a validé le formatage, les tests, le Quality Gate, l’entraînement MLflow et JMeter. Le déploiement était désactivé pendant cet essai.

Le workflow ci-cd.yml valide le backend avant publication. Sans serveur externe, il crée une instance SonarQube isolée sur le runner. Ses résultats ne conservent aucun historique entre deux exécutions. Les secrets SONAR_TOKEN et SONAR_HOST_URL permettent de choisir un serveur persistant. Le scanner attend la décision du Quality Gate.

Le [troisième pipeline](https://github.com/Oumy1312/smarthire-mlops/actions/runs/51343679569) cible le plan Linux F1 gratuit en Espagne Centre. Les identifiants de ressources dans .github/azure.json servent à la connexion OIDC. L’identité gh-smarthire-tp est fédérée avec la branche main du dépôt Oumy1312/smarthire-mlops. Son rôle Website Contributor porte uniquement sur la Web App. La première connexion a échoué avec AADSTS700213. Le sujet OIDC enregistré dans Azure doit correspondre exactement à celui du job, y compris les identifiants numériques de GitHub. La correction conserve la restriction sur main. Le paquet comprend le modèle retenu et les dépendances de l’API. Le démarrage utilise app.inference:app.

Le workflow Monitoring Azure démarre après un pipeline réussi. Il lance Docker Compose sur un runner temporaire, soumet deux profils synthétiques puis vérifie les deux classes, la disponibilité, le tableau Grafana et les trois règles. Les fichiers JSON figurent dans monitoring-evidence. La supervision continue nécessite de laisser tourner la pile Docker. Les alertes concernent une indisponibilité de 1 minute, un P95 supérieur à 500 ms pendant 2 minutes ou plus de 5 % d’erreurs serveur pendant 2 minutes.

## Expériences restant à documenter

Sur une branche de démonstration isolée, exécuter séparément les essais du chapitre 16 et rétablir le code entre deux essais. Pour chaque essai conserver le commit, le lien du job, son résultat et la version déployée avant et après.

- Introduire successivement un import inutilisé, un défaut de formatage et une assertion fausse pour observer Ruff, Black et Pytest.
- Tester un Quality Gate en échec puis SMART_HIRE_MIN_F1=1.01 dans le job training et SMART_HIRE_MAX_P95_MS=1 dans performance.
- Rétablir les seuils, vérifier le déploiement et les trois routes, puis modifier le nombre d’arbres et comparer les runs MLflow.
- Sur la Web App de démonstration, vérifier les courbes sous charge et la détection d’une interruption contrôlée, puis confirmer le retour au vert.
