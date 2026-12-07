# Reprise : conserver Hakili, revenir au produit minimum NOMA

Mis à jour le 7 décembre 2026.

## Ce qui est décidé

MeMo est une piste Hakili. La [roadmap](roadmap.md) conserve l'ambition de série de modèles et le [protocole](memo-experiment.md) décrit la première comparaison proposée. La préparation conceptuelle permet de reprendre NOMA maintenant ; lancer l'entraînement n'est pas un préalable au travail produit.

## État de l'implémentation

Les changements de cette reprise sont documentaires. Le produit NOMA n'a pas été modifié et aucune expérience MeMo n'a été exécutée.

Le dépôt produit repéré est `Y7-Labs/noma-core-software`. La copie locale `/home/aiobi6/Projects/noma-core-software` contient des changements en cours, notamment de documentation et d'audit. Ne pas les écraser, les intégrer ou les publier sans les examiner. Le site `Y4NN777/nomai-website` est un dépôt distinct.

## Première séance produit

1. Lire les instructions du dépôt produit et identifier sa branche de référence, ses changements en cours et la version réellement utilisée par les clients.
2. Confronter le PRD v3.0 du dossier consolidé du 6 décembre à l'implémentation : « fonctionne », « à vérifier », « manque », « recherche ».
3. Rejouer un parcours complet : entrer un document, le retrouver, le consulter, corriger ses informations, vérifier les accès et l'export. Vérifier sauvegarde/restauration selon l'environnement disponible.
4. Relever les blocages et demandes observées ; choisir un seul lot utile de mise à jour avec un résultat attendu et un test d'acceptation concret.
5. Coder ce lot, le vérifier, puis préparer sa livraison dans l'environnement choisi. Identifier la cible avant toute modification d'une instance client.

## Tableau à remplir après inspection

| Parcours | Preuve de l'état actuel | Problème observé | Priorité et critère d'acceptation |
| --- | --- | --- | --- |
| Entrée et traitement des documents | À vérifier | À observer | À décider |
| Organisation, correction et recherche | À vérifier | À observer | À décider |
| Consultation, permissions et partage | À vérifier | À observer | À décider |
| Sauvegarde, export et exploitation | À vérifier | À observer | À décider |

Ce tableau n'est pas un audit réalisé. Le besoin métier et les vérifications déterminent le premier lot ; la roadmap de recherche ne le préjuge pas.

## Pour reprendre Hakili plus tard

Lire `research/roadmap.md`, puis `research/memo-experiment.md`. Prochaine action : choisir le responsable et les moyens, préparer le petit fonds fictif et ses références humaines. Les sources clients, les langues supplémentaires et les modèles finaux ne sont pas encore choisis.
