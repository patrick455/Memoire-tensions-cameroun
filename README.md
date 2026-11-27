# Prédiction et cartographie des tensions sociales au Cameroun

Mémoire de **Fotsing Sah Vivien Patrick**. Ce dépôt contient le code et la version actuelle du mémoire (`memoire/`). Les résultats complets, les annotations et les compléments seront ajoutés une fois le travail validé.

**Question de recherche.** Le texte de la presse camerounaise, traité par NLP, améliore-t-il la prédiction hebdomadaire, par région, des manifestations et émeutes enregistrées par ACLED ?

- **H1** : les variables de presse (bloc B) améliorent la prédiction au-delà de l'historique ACLED.
- **H3** : les variables de voisinage spatial (bloc C) l'améliorent.
- La référence à battre est **B2**, la part de semaines en tension de la région sur les 52 semaines précédentes.

---

## 1. Ce qui a été fait

### 1.1 Données ACLED
- Export ACLED pour le Cameroun, du 01/09/2016 au 12/10/2026, agrégé par semaine (samedi → vendredi), par région (admin1) et par type d'événement.
- **Panel** : 10 régions × 528 semaines.
- **Période principale** : 07/01/2017 → 30/11/2024, soit 413 semaines et 1 041 événements Protests + Riots. Elle s'arrête avant la rupture de couverture d'ACLED de fin 2024.
- **Cible** : y = 1 si la région compte au moins une manifestation ou émeute pendant la semaine t + h, pour h = 1 à 4 semaines. La prévalence est de 18,2 %.
- **Dépendance spatiale de départ** : Moran hebdomadaire moyen de −0,075, avec seulement 2,8 % de semaines significatives. Le I global vaut 0,086 (p = 0,34) : l'autocorrélation spatiale n'est pas mise en évidence, mais avec 10 régions le test a peu de puissance.

### 1.2 Corpus de presse
- **Collecte et fusion** : 170 968 textes de quatre sources, Actu Cameroun, Cameroon Tribune, Journal du Cameroun et Mimi Mefo Info. Le corpus brut est dominé à 87,65 % par Actu Cameroun.
- **Premier échantillon** : 2 500 articles, 625 par source, stratifiés par année.
- **Nouvel échantillon** (`notebooks/01_…`) : **17 200 textes**, 4 300 par source, stratifiés par année avec au moins 50 textes par année active.
  - Seuls les textes d'au moins 300 caractères sont retenus.
  - Aucun filtre par mots-clés ni par langue.
  - Le tirage est reproductible (graine 20261031).

### 1.3 Annotation manuelle
- **1 310 textes** annotés dans Label Studio par un seul annotateur, selon un schéma à cinq champs : langue, pertinence, région, tonalité, thème.
  - 1 005 textes viennent de l'échantillon de 2 500.
  - 305 viennent d'une campagne 2 tirée au hasard dans le corpus complet, avec des poids de sondage.
- **Critère de pertinence strict** : un texte est pertinent s'il traite de tensions sociales, de conflits, de crises, de revendications, de dysfonctionnements des services publics ou d'enjeux socio-politiques et sécuritaires **au Cameroun**. Le sport, la culture, le divertissement, les faits divers privés et les textes hors Cameroun sont exclus. Les textes « Uncertain » sont comptés non pertinents.
- **Résultat** : 328 textes pertinents (25 %), 55 incertains.

### 1.4 Pipeline NLP et annotation automatique (`notebooks/02_…`)
- Régressions logistiques sur TF-IDF (mots et caractères) apprises sur les annotations manuelles. La région s'appuie aussi sur un dictionnaire de lieux : villes, départements et noms de régions, en français et en anglais.
- La fiabilité est mesurée **uniquement sur les annotations manuelles**, par validation croisée, chronologiquement et sur un échantillon externe. Les étiquettes automatiques ne servent jamais à évaluer ni à réentraîner.
- Annotation automatique des textes sans étiquette manuelle : 1 495 textes de l'échantillon de 2 500, puis les 17 200 textes du nouvel échantillon.

### 1.5 Fusion presse × ACLED et modèles (`notebooks/03_…`)
- Les textes sont agrégés par **région × semaine**, la semaine de l'article étant alignée sur la semaine ACLED.
- **Blocs de variables** :

| Bloc | Contenu | Variables |
|---|---|---|
| A | historique ACLED : compteurs, retards, moyennes mobiles, temps depuis le dernier événement | 14 |
| B | presse/NLP : textes pertinents, écart z, textes nationaux, textes négatifs, thèmes | 18 |
| C | voisinage spatial | 3 |
| E | calendrier | 3 |
| F | couverture presse | 3 |
| REG | indicatrices de région | 10 |

- Des tests anti-fuite vérifient que chaque variable de la semaine t n'utilise que l'information connue à t.
- **Configurations** : E1 = A + REG ; E2 = A + E + F + REG (sans NLP) ; E3 = E2 + C ; E4 = E2 + B ; E5 = tous les blocs ; E6 = B + E + F + REG (NLP seul).
- **Modèles** : régression logistique, forêts aléatoires (10 graines) et gradient boosting.
- **Protocole** :
  - entraînement de 2017 à avril 2022 ;
  - validation en avant en 4 plis (avril 2022 → juillet 2023), avec un intervalle de garde ;
  - **test final unique** d'août 2023 à novembre 2024 (680 observations, 162 positifs à h = 1) ;
  - calibration isotonique et seuil choisi par F2 ;
  - IC à 95 % par bootstrap de blocs de 4 semaines (1 000 tirages).
- **Règle de décision fixée à l'avance** : une hypothèse est soutenue si la différence est positive, si l'IC exclut 0 et si la différence dépasse deux fois l'écart-type entre graines.

---

## 2. Résultats actuels (échantillon de 2 500 articles)

### 2.1 Pipeline NLP (évalué sur les 1 310 annotations manuelles)

| Tâche | Résultat |
|---|---|
| Langue (règle des mots-outils) | 99,6 % d'accord |
| Pertinence, validation croisée 5 plis | PR-AUC 0,809 ; ROC-AUC 0,917 ; F1 0,750 (précision 0,69, rappel 0,82) |
| Pertinence, test chronologique (≥ 2022) | PR-AUC 0,649 ; F1 0,629 |
| Pertinence, test externe (campagne 2) | PR-AUC 0,881 ; F1 0,798 |
| Tonalité (négatif / autre) | exactitude 0,857, contre 0,869 en répondant toujours « Negative » : **aucun gain** |
| Thèmes (9 classes) | exactitude 0,604 (classe majoritaire 0,365) ; F1 macro 0,404 |
| Région (dictionnaire + classifieur) | couverture 89 %, exactitude 95 % quand une région est attribuée |

Après agrégation, seuls **7,4 % des couples région-semaine** contiennent au moins un texte pertinent attribué à une région. Le signal de presse est donc très clairsemé.

### 2.2 Prédiction (test final, PR-AUC)

| Modèle | h = 1 | h = 2 | h = 3 | h = 4 |
|---|---|---|---|---|
| B0 taux de base | 0,356 | 0,360 | 0,358 | 0,358 |
| B1 persistance | 0,326 | 0,299 | 0,334 | 0,317 |
| **B2 taux glissant 52 semaines** | **0,468** | **0,475** | **0,481** | **0,477** |
| E1-RF (historique ACLED) | 0,510 | 0,501 | 0,440 | 0,481 |
| E2-RF (sans NLP) | 0,516 | 0,487 | 0,483 | 0,486 |
| E3-RF (+ voisinage) | 0,464 | 0,452 | 0,442 | 0,519 |
| E4-RF (+ NLP) | 0,474 | 0,485 | 0,485 | 0,462 |
| E5-RF (tous les blocs) | 0,468 | 0,437 | 0,437 | 0,484 |
| E6-RF (NLP seul) | 0,349 | 0,334 | 0,331 | 0,334 |

Les modèles retenus sur la validation sont E3-RF (h = 1), E3-HGB (h = 2), E5-RF (h = 3) et E4-RF (h = 4). Leur ROC-AUC sur le test va de 0,76 à 0,79.

### 2.3 Hypothèses

| Comparaison (forêts) | h = 1 | h = 2 | h = 3 | h = 4 |
|---|---|---|---|---|
| **H1** : E4 − E2 | −0,039 [−0,069 ; −0,008] | +0,002 [−0,032 ; +0,028] | +0,001 [−0,015 ; +0,029] | −0,029 [−0,056 ; +0,001] |
| **H3** : E3 − E2 | −0,050 [−0,084 ; −0,023] | −0,033 [−0,069 ; +0,001] | −0,043 [−0,081 ; −0,009] | +0,035 [0,000 ; +0,074] |

- **H1 n'est soutenue à aucun horizon.** Ajouter la presse n'améliore pas la prédiction et la dégrade même à h = 1. C'est vrai pour les trois familles de modèles.
- **H3 n'est soutenue à aucun horizon.** Le seul écart positif (h = 4) est à la limite de l'IC.
- **Aucun modèle ne bat B2** : 0 écart significativement positif sur 24 comparaisons. Les modèles les plus simples sont au niveau de B2, mais pas au-delà.
- **Lecture** : à cette échelle, l'information utile tient surtout au **niveau** de tension propre à chaque région, que B2 capte déjà. La dynamique semaine par semaine reste peu prévisible.

### 2.4 Robustesse : annotations automatiques (2 500 articles)

| Variante | Textes pertinents | Couples région-semaine avec texte | H1 | H3 | Écarts à B2 positifs |
|---|---|---|---|---|---|
| Référence (prédictions du carnet) | 670 | 7,4 % | aucun horizon | aucun horizon | 0 / 24 |
| Auto strict (`relevance`) | 614 | 6,2 % | aucun horizon | h = 4 seulement, à la limite | 0 / 24 |
| Auto large (`dans_le_sujet`) | 958 | 9,3 % | aucun horizon | aucun horizon | 0 / 24 |

La conclusion ne dépend pas de la façon dont les textes non annotés à la main sont étiquetés.

D'autres analyses de sensibilité vont dans le même sens :
- **Seuil k = 2 ou 3 pour la cible** : E4-RF (avec NLP) reste sous E1-RF, avec 0,219 contre 0,222 pour k = 2 et 0,052 contre 0,069 pour k = 3. B2 est au même niveau ou au-dessus (0,215 et 0,088).
- **Après la rupture de couverture ACLED** : B2 fait mieux que E1-RF, avec 0,691 contre 0,687 sur le déficit rétrocodé et 0,719 contre 0,696 sous le nouveau régime de sources.

### 2.5 En cours : échantillon de 17 200 textes

Le carnet `03_analyse_memoire_17200.ipynb` est prêt et testé, mais **pas encore exécuté sur les données réelles**. Il relance toute l'analyse sur les 17 200 textes annotés automatiquement avec le critère strict, soit environ 7 fois plus de presse, avec les quatre sources à égalité. Il ajoute trois analyses :
- H1 source par source ;
- l'effet de la taille du corpus (2 500 → 17 200 textes) ;
- une comparaison directe avec les résultats ci-dessus.

La question est de savoir si un signal de presse plus dense (aujourd'hui 7,4 % des couples région-semaine) change la conclusion. Cette section sera mise à jour avec les résultats.

---

## 3. Contenu du dépôt

```
├── README.md
├── environment.yml                          environnement conda « cartographie »
├── .gitignore                               exclut les données, le texte des articles, les sorties et les secrets
├── notebooks/
│   ├── 01_creation_echantillon_17200.ipynb  tirage de l'échantillon de 17 200 textes
│   ├── 02_annotation_automatique.ipynb      NLP : apprentissage, fiabilité, annotation automatique
│   └── 03_analyse_memoire_17200.ipynb       analyse complète du mémoire
├── scripts/
│   └── graphiques_tendances.py              figures descriptives des tendances ACLED
└── memoire/
    └── Memoire_Fotsing_Sah_Vivien_Patrick_ameliore.pdf   version actuelle du mémoire
```

## 4. Données (non incluses)

Les données sont à placer dans `ACLED_DATA/` à la racine, un dossier ignoré par Git.

- **Export ACLED** : les conditions d'ACLED interdisent de redistribuer les données brutes.
- **Corpus de presse** (`presse_corpus_master_v1.csv`) et **échantillons** : ils contiennent le texte intégral des articles, protégé par le droit d'auteur.
- **Exports Label Studio** (`project-*-at-*.json`, `annotation_campagne2/a_annoter.csv`) : ils contiennent le texte des articles.
- **Annotations automatiques** des 17 200 textes : sortie du carnet 02.

## 5. Exécution

```bash
conda env create -f environment.yml && conda activate cartographie
cd notebooks
jupyter lab        # exécuter 01, puis 02, puis 03
python ../scripts/graphiques_tendances.py
```

Les chemins des données se règlent dans la première cellule de chaque carnet (`CHEMIN_ACLED_DATA`, `CHEMIN_ECHANTILLON`, `CHEMIN_ANNOTATIONS_AUTO` dans le carnet 03). Le carnet 03 dure de 45 à 75 minutes et a été testé avec pandas 3.0.5 et scikit-learn 1.9.
