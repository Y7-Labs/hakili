# Hakili : trajectoire de recherche et développement de modèles

Date : 7 décembre 2026. Statut : plan conceptuel de travail, expériences non lancées.

## Direction

Construire progressivement une série de modèles adaptés aux documents, aux langues et aux savoirs africains, en commençant par des tâches documentaires observables. Une méthode externe comme MeMo peut être étudiée et adaptée dans ce programme ; elle ne constitue pas à elle seule la vision de Hakili.

Hakili conserve son autonomie scientifique. NOMA apporte des questions métier et prépare des contenus documentaires ; seules des sources autorisées, structurées et annotées peuvent alimenter la recherche. Les capacités validées peuvent ensuite enrichir NOMA. Consulter un document dans NOMA ne donne pas le droit de l'utiliser pour l'entraînement.

## Point de départ vérifié dans ce dépôt

- [RS-001](rs001.md) et [observations](findings.md) : première étude documentaire avec Soma, limites de lecture et de représentation des caractères documentées.
- [RS-003](training-handwriting-recognizers.md) : adaptation supervisée de reconnaisseurs manuscrits, avec résultats et limites. Le rapport existant reste la référence des mesures.
- [Vision](vision.md) : documents et manuscrits comme premier terrain, ambition plus large sur les langues, la voix, les connaissances et la multimodalité.
- Aucun entraînement MeMo ni résultat associé n'est établi par cette roadmap.

Le dossier Nomaï consolidé du 6 décembre 2026 a été consulté localement : PRD v3.0, principes de conception v1.0, trajectoire v1.0 et programme Hakili v2.0. Ces documents internes ne sont pas republiés ici. Leur statut « exigence » ne vaut pas preuve d'une fonction livrée.

## Axes et progression

| Axe | Question | Prochaine étape | Preuve attendue |
| --- | --- | --- | --- |
| Documents et manuscrits | Peut-on lire correctement les unités utiles aux métiers ? | Reprendre les limites RS-001/RS-003, conventions de transcription et champs critiques | Évaluation indépendante par source, erreurs visibles, coût de correction |
| Structure et extraction | Peut-on produire des informations structurées fiables ? | Choisir une tâche : catégorie, champ ou tableau ; préparer les références humaines | Comparaison à une méthode simple, exactitude des champs et conservation de la source |
| Mémoire et relations | Une mémoire entraînée aide-t-elle à relier les faits de plusieurs documents ? | [Expérience MeMo proposée](memo-experiment.md) | Comparaison contrôlée à la recherche documentaire, qualité et coût mesurés |
| Langues et voix | Quelles tâches locales sont utiles et évaluables ? | Choisir avec des locuteurs une langue et un usage ; qualifier les droits | Références adaptées, protocole et validation des locuteurs |
| Multimodalité | Quand combiner texte, image et voix apporte-t-il un gain ? | Partir d'une limite démontrée d'une tâche précédente | Gain attribuable à la modalité ajoutée et moyens de calcul compatibles |

Les deux derniers axes restent exploratoires. Leur présence ne promet ni modèle disponible ni date de livraison.

## Jalons proposés, sans calendrier imposé

| Jalon | Travail | Condition pour continuer |
| --- | --- | --- |
| H0 : préserver | Référencer acquis, questions et prochain point de reprise | Cette roadmap, protocole MeMo et [note de reprise](next-session.md) versionnés |
| H1 : définir | Choisir un cas documentaire, les sources, les questions et les moyens | Protocole figé, droits établis, responsables et plafond de calcul renseignés |
| H2 : établir la référence | Mesurer les méthodes simples sur des textes vérifiés | Résultats bruts conservés, erreurs comprises, évaluation utilisable |
| H3 : expérimenter | Préparer les données et tester une mémoire entraînée | Comparaison équitable, provenance des exemples et absence de fuite des questions test |
| H4 : éprouver | Vérifier sources, contradictions, mises à jour, permissions et ressources | Limites explicites, résultats reproductibles ; sinon révision ou arrêt |
| H5 : décider du transfert | Examiner un usage NOMA avec un besoin concret | Valeur métier, sources vérifiables, accès et exploitation validés |

MeMo commence en H1. Le travail produit NOMA reprend après H0 ; il n'attend pas H3, H4 ou H5. Langues, voix et multimodalité ne bloquent pas cette reprise.

## Registre de décisions du 7 décembre

| Décision | Statut | Conséquence |
| --- | --- | --- |
| Étudier MeMo dans Hakili | Direction demandée par le fondateur | Piste de recherche, aucune promesse produit |
| Sauvegarder la trajectoire avant de reprendre le produit | Demandé par le fondateur | Livrer les documents et un point de reprise exploitable |
| Commencer sur des textes français vérifiés | Proposition expérimentale | Isoler la mémoire des erreurs OCR ; élargir après résultat |
| Comparer à une recherche documentaire avec le même modèle de réponse | Proposition expérimentale | Éviter d'attribuer au modèle mémoire un gain dû au protocole |
| Dates, budget, sources réelles et matériel | À renseigner avant exécution | Aucun achat, appel payant ou entraînement lancé par ce plan |

Les propositions chiffrées du protocole sont des paramètres de départ révisables avant le gel de l'expérience. Elles ne sont pas des performances acquises.

## Prochaine action

Reprendre le produit minimum NOMA avec un inventaire de l'existant et une liste courte de corrections. La [note de reprise](next-session.md) précise les informations à vérifier pour commencer à coder sans confondre exigences, implémentation et recherche.
