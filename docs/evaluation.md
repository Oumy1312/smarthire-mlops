# Évaluation du moteur

Jeu annoté à la main, mesuré par `pytest` (`test_jeu_annote_f1` et `test_correlation_et_top10_humains`). L'encodeur est le mode lexical par défaut. MiniLM n'est pas chargé pour cette mesure.

## Extraction des compétences

Onze textes courts, chacun avec l'ensemble de compétences attendu. La moyenne du F1 est **0,987**, au-dessus du seuil de 0,80.

Les textes couvrent les alias (JS, k8s, React.js), les graphies proches et les compétences transversales du dictionnaire. Ce n'est pas un corpus externe de CV complets.

## Score et top 10

Douze CV sont comparés au même poste : React obligatoire, PostgreSQL souhaitée, niveau confirmé. Un score humain, posé d'après le texte avant la mesure, va de 0,96 pour le profil le plus proche à 0,12 pour le plus éloigné.

La corrélation de Pearson entre le score du moteur et ce jugement est **0,910**, au-dessus de 0,70.

Les dix premiers du moteur et les dix premiers du jugement humain ont **9 CV en commun**, au-dessus de 7.

Le verdict candidat reprend le même calcul : au-dessus de 0,60 et sans obligatoire non détectée, « CV adapté, vous pouvez postuler », sinon « CV à modifier ».
