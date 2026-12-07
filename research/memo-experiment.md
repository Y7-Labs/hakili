# Expérience proposée : mémoire documentaire avec MeMo

Date : 7 décembre 2026. Statut : protocole conceptuel, non exécuté. Identifiant de travail : HAK-MEMO-01, sans modifier la numérotation historique RS.

## Question et hypothèses

Sur de petits dossiers en français, une mémoire entraînée à partir de documents améliore-t-elle les réponses nécessitant plusieurs pièces, à modèle de réponse et budget comparables ? Le gain éventuel reste-t-il utile quand on exige des preuves et des informations actualisées ?

- H1 : la préparation de relations entre pièces peut améliorer les réponses croisées.
- H2 : une partie du gain peut provenir des questions synthétiques ou du dialogue structuré, plutôt que de l'entraînement de la mémoire.
- H3 : modifications et références exactes peuvent favoriser une récupération directe des pièces.

Ces hypothèses appartiennent à Hakili et restent à tester.

## Référence externe et limites de lecture

MeMo prépare des questions-réponses à partir de documents, entraîne un modèle mémoire, puis le fait interroger par un modèle de raisonnement gelé. La publication reconnaît des coûts de préparation et d'entraînement, une capacité mémoire limitée et des questions ouvertes d'attribution et d'accès. Les expériences publiées ne valident pas notre contexte documentaire. Sources : [article v2, sections 4 et annexes A-C](https://arxiv.org/html/2605.15156v2), [code des auteurs](https://github.com/arunv3rma/MeMo/tree/a679d322cf7723185f14603a67595bf0bdf98c69).

La discussion précédente utilisait la v1. La v2, datée du 20 mai 2026, est la référence proposée pour cette étude. Révision du code repérée le 7 décembre : `a679d322cf7723185f14603a67595bf0bdf98c69`. Inspection des scripts, dépendances et licences de chaque modèle à compléter avant exécution ; le code externe n'a pas été exécuté ici.

## 1. Préparer un terrain limité

Proposition : 10 dossiers fictifs de 3 pièces chacun, soit 30 textes courts français, puis 10 pièces sans rapport pour tester le bruit. Les créer sans données réelles de clients. Fixer la longueur et les liens attendus dans un manifeste avant toute génération de questions d'apprentissage. D'éventuels documents publics feront l'objet d'une seconde expérience après vérification de leurs droits.

Exemple fictif : demande d'achat, compte rendu de validation et décision finale. Une question demande le montant retenu et la raison de sa modification, dont les preuves se trouvent dans deux pièces. Utiliser des noms et références artificiels pour limiter la connaissance préalable du modèle.

Chaque source porte un identifiant, une version, une empreinte et une origine ; chaque fait vérifié renvoie à un passage. Séparer fait explicite, rapprochement humain et inférence proposée. Aucun document du dossier interne de Nomaï n'est utilisé comme donnée d'entraînement par défaut.

Commencer avec des textes vérifiés. Les scans et l'OCR forment une condition ultérieure sur les mêmes contenus, pour mesurer séparément l'effet des erreurs d'extraction.

## 2. Construire une évaluation tenue à l'écart

Proposition de 100 questions relues humainement :

| Groupe | Nombre | Ce que l'on vérifie |
| --- | ---: | --- |
| Fait d'une seule pièce | 20 | Noms, dates, montants et références |
| Croisement de plusieurs pièces | 40 | Combinaison réelle de preuves, sans raccourci dans une seule pièce |
| Version, chronologie ou contradiction | 20 | Distinguer faits successifs et désaccords |
| Absence de réponse ou ambiguïté | 20 | Signaler une information insuffisante |

Sceller 20 questions de développement et 80 de test, stratifiées par groupe ; ne pas les produire avec les mêmes modèles/prompts que les exemples d'apprentissage. Un relecteur humain vérifie chaque réponse, les passages probants et les variantes acceptables. Geler le test avant l'apprentissage et journaliser toute correction de sa référence.

Ici les documents à mémoriser sont volontairement connus : on mesure l'accès à leur contenu avec des questions nouvelles. Le texte source peut donc être appris ; les questions et réponses de test ne doivent jamais entrer dans la génération des exemples, les prompts, le choix des hyperparamètres ou des checkpoints. Contrôler doublons et paraphrases avec la réserve d'évaluation. Cela ne démontre pas la généralisation à de nouveaux dossiers ; celle-ci nécessitera une expérience distincte avec des groupes de sources séparés.

## 3. Comparer les méthodes

| Condition | Rôle |
| --- | --- |
| A : modèle sans documents | Mesurer la connaissance préalable et les réponses inventées |
| B : recherche documentaire simple, puis réponse | Référence pratique : recherche lexicale ; hybride si justifiée et figée sur développement |
| C : même recherche, dialogue structuré | Isoler le bénéfice de la décomposition en sous-questions |
| D : recherche dans les questions-réponses synthétiques, dialogue structuré | Isoler la contribution des données préparées sans entraîner de mémoire |
| E : mémoire entraînée, dialogue structuré | Tester l'apport supplémentaire de la mémoire paramétrique |
| F : passages probants fournis directement | Diagnostic avec les bonnes pièces, pas une cible garantie ni un concurrent déployable |

Même modèle de réponse, même version, même question utilisateur et mêmes plafonds d'interactions et de tokens pour C, D et E. Journaliser coûts réels et nombres d'appels, pas seulement les plafonds. Le modèle générateur des exemples reste fixe. Aucun bras n'obtient les réponses de test. Réserver F à l'évaluation diagnostique après gel des configurations.

Prérégistrer sur développement les tailles de passages, paramètres de récupération, nombre de tours et prompts. Les choix sont figés avant l'ouverture du test. Si les moyens limitent les comparaisons, réduire le périmètre annoncé plutôt que prétendre à une reproduction complète.

## 4. Construire la mémoire après validation des données

1. Extraire les faits, consolider les recoupements, vérifier les formulations, travailler l'identification des entités et les relations entre pièces.
2. Conserver pour chaque exemple synthétique un registre séparé des passages sources, de sa version, du générateur et de sa validation. Ce registre sert à auditer l'apprentissage ; il ne prouve pas une réponse générée ultérieurement.
3. Auditer d'abord 100 exemples, ou tous si moins : au moins 95 % doivent être étayés et aucun champ critique faux ne doit rester dans les exemples acceptés. Sinon corriger la préparation avant l'entraînement.
4. Faire un essai de faisabilité sur le développement avec un petit modèle mémoire. Le modèle, sa licence, sa révision, la méthode d'adaptation et les ressources restent à choisir après inventaire matériel.
5. Vérifier les modules réellement adaptés si une méthode légère de type LoRA est retenue. La traiter comme une variante expérimentale, pas comme une reproduction équivalente du papier.
6. Choisir le checkpoint uniquement sur développement ; conserver graines, configurations, sorties et échecs. Viser trois graines d'entraînement si le budget le permet ; sinon annoncer le résultat exploratoire d'un seul entraînement et répéter les inférences.

## 5. Mesures et décision proposée

- Exactitude par groupe et dossier, avec contrôle strict des montants, dates et références ; réponses évaluées en aveugle par rapport au nom de la méthode.
- Proportion d'affirmations étayées, références fabriquées, contradictions non détectées et abstentions correctes. Une réponse de la mémoire n'est jamais comptée comme preuve documentaire.
- Temps de préparation, correction humaine, apprentissage et réponse ; tokens, RAM/VRAM, matériel, énergie si mesurable et coût total. Séparer coût initial, coût par question et coût de mise à jour.
- Différences appariées par question, puis incertitude regroupée par dossier. Avec seulement 10 dossiers et un petit test, rapporter les effectifs et éviter toute conclusion générale.

Critères exploratoires proposés avant résultat : au moins 10 points de gain sur les questions croisées du test face au meilleur bras C/D sélectionné sur développement ; aucune hausse du taux d'erreurs sur les champs critiques ou d'affirmations non étayées ; respect du plafond fixé en section 7. Ces critères motivent une étude plus large, jamais une intégration automatique. Si l'incertitude ne permet pas de départager les méthodes, le résultat est inconclusif.

Une reproduction de recherche sans citations peut être évaluée pour sa justesse. Pour envisager NOMA, ajouter une récupération indépendante des pièces et vérifier chaque affirmation retenue. Cette variante « mémoire + vérification » constitue un bras séparé, dont tout le coût est mesuré. Un registre d'apprentissage ou un simple identifiant de document généré ne suffit pas.

## 6. Tests à mener seulement si la comparaison initiale est utile

- Ajouter les 10 pièces parasites à toutes les conditions concernées. Pour E, reconstruire la mémoire sur ce nouveau fonds ; mesurer aussi ce surcoût.
- Modifier un montant et ajouter une décision qui remplace la précédente : comparer réentraînement et mise à jour de l'index, puis mesurer faits actuels, faits historiques et régressions.
- Retirer une pièce et révoquer un accès dans un environnement de test : mesurer si une information apprise reste révélable. Un filtre de récupération ne retire pas une information déjà apprise ; ne pas supposer qu'un prompt règle ce problème.
- Tester une séparation des mémoires par périmètre autorisé avant toute donnée sensible. Le premier fonds fictif suppose un seul périmètre commun ; il ne valide pas les permissions individuelles.
- Reprendre les mêmes questions sur des textes issus d'OCR, puis sur d'autres types documentaires et langues avec des références adaptées.

Fusionner des modèles mémoire est une étude ultérieure. Une décision de transfert NOMA exige en plus sources vérifiables, gestion des versions et des accès, correction humaine, exploitation locale et valeur métier démontrées.

## 7. Moyens et point de départ de l'exécution

Ordre : jeu fictif et références humaines → méthode B → contrôles A/F → C/D → audit des exemples → faisabilité E → comparaison figée → rapport et décision. Ne pas engager un entraînement complet avant le contrôle des données.

Avant le premier calcul, renseigner dans la fiche d'exécution : responsable, disponibilité de relecture, matériel et mémoire disponibles, modèles et licences, plafond d'heures de calcul, plafond de dépense et arrêt automatique. Ces valeurs restent ouvertes ; ce document ne lance ni location GPU ni appels payants. Si le calcul disponible est insuffisant, livrer le fonds et les comparaisons sans entraînement et garder E en attente.

## 8. Trace à conserver

Prévoir sous `data/private/hak-memo-01/` : manifeste des sources et versions, références humaines, séparation développement/test, exemples acceptés/rejetés, prompts, configurations, journaux, checkpoints et sorties par question. Ce chemin est déjà couvert par l'exclusion `data/private/`.

Dans Git : protocole, scripts originaux futurs, versions, résultats agrégés vérifiés et décision. La publication de données, de poids ou de contenu confidentiel nécessite ses propres droits et autorisations. Rapport final attendu : comparaison, analyse des échecs, coût, limites et décision « poursuivre / revoir / arrêter ».

État actuel : documents de planification seulement. Aucune donnée créée, aucun exemple généré, aucun modèle entraîné et aucun résultat MeMo Hakili annoncé.
