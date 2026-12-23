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

## Expériences du chapitre 16

Le [workflow isolé](https://github.com/Oumy1312/smarthire-mlops/actions/runs/51373811561) exécute les six expériences négatives dans des environnements jetables. Les modifications sont temporaires et les contrôles doivent signaler précisément la faute attendue. Cette adaptation regroupe les essais dans une seule exécution au lieu de publier six versions défectueuses sur la branche de livraison.

| Essai | Détection vérifiée |
|---|---|
| Import inutilisé | Ruff F401 |
| Formatage incorrect | Black demande une modification |
| Assertion fausse | Pytest compte un échec |
| Couverture minimale de 100 % sans fichier de couverture | Quality Gate en erreur avec 0 % sur cette analyse isolée |
| F1 exigé de 1,01 | Refus du modèle avant enregistrement |
| P95 limité à 0 ms | 3 ms mesurées sur le runner, validation refusée |

Le même plan JMeter sur le runner donne 200 requêtes et aucune erreur. Le rapport distingue ces mesures des essais Windows. Les deux environnements utilisent un serveur proche de JMeter, ce qui exclut le temps de transit vers Azure.

La forêt à 120 arbres atteint 0,9573 en F1 macro contre 0,9558 à 100 arbres. La régression logistique garde son avance avec 0,9931. Les 40 tests du backend passent avec la nouvelle vérification des prérequis. Le champ model_prediction conserve l’estimation brute. La réponse prediction exige un avis favorable du modèle et le respect des prérequis métier.

## Présentation sur le poste Windows

1. Dans la racine du nouveau projet, ouvrir [Swagger](https://smarthire-mlops-oumy1312.azurewebsites.net/docs). Utiliser exclusivement les six valeurs numériques de démonstration.
2. Pour relancer la supervision locale, utiliser les commandes ci-dessous. La configuration du poste dans monitoring/.env est privée. Pour un autre poste, définir les deux variables indiquées plus haut.
3. Ouvrir [le tableau Grafana](http://127.0.0.1:3000/d/smarthire-prod) avec le compte admin et le mot de passe local indiqué par GRAFANA_PASSWORD dans monitoring/.env. Choisir les quinze dernières minutes pour observer les requêtes.
4. Lancer la démonstration puis consulter [Prometheus](http://127.0.0.1:9090/targets). Les compteurs sont propres au processus et repartent de zéro à chaque redémarrage.
5. Consulter [le relevé des workflows](https://github.com/Oumy1312/smarthire-mlops/blob/tp/preuves/docs/releve.md) pour distinguer les versions ayant échoué des versions effectivement déployées.

~~~powershell
Push-Location monitoring
docker compose -p smarthiretp up -d
Pop-Location
python monitoring/demo.py
~~~

Les trois règles Grafana sont évaluées sur le PC tant que Docker est actif. Aucun canal de notification externe n’a été configuré. Le workflow GitHub fournit une vérification ponctuelle après livraison. Le plan gratuit peut présenter un démarrage à froid.

## Résultats du déploiement et de la reprise

Les [six étapes du pipeline](https://github.com/Oumy1312/smarthire-mlops/actions/runs/51397809523) ont réussi sur le commit 9fcf026. La [vérification après livraison](https://github.com/Oumy1312/smarthire-mlops/actions/runs/51399407737) a confirmé la collecte des compteurs, huit panneaux Grafana et trois règles. Le [rapport PDF](SmartHire-TP-Azure.pdf) présente les résultats et les limites de la validation.

Le 23 décembre 2026, l’arrêt temporaire a concerné exclusivement la Web App du TP. Les [mesures UTC](disponibilite.csv) proviennent de Prometheus et de Grafana sur le poste local. Elles indiquent la première observation de chaque changement, avec environ dix secondes entre deux lectures.

| UTC | Observation |
|---|---|
| 17 h 53 min 45 s | Cible disponible avant arrêt |
| 17 h 54 min 06 s | Prometheus signale up = 0 |
| 17 h 54 min 37 s | Alerte en attente |
| 17 h 55 min 37 s | Alerte déclenchée et redémarrage demandé |
| 17 h 56 min 48 s | Retour à up = 1 |
| 17 h 57 min 08 s | Alerte résolue |

Les 162 secondes entre les deux changements de disponibilité comprennent la durée de l’essai, le démarrage à froid et le délai de collecte. Ce résultat ne mesure pas une garantie de disponibilité du service.
