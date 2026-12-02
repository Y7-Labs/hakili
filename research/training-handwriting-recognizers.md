# RS-003 — Adaptation supervisée à l'écriture manuscrite

**Question.** À budget fixé, l'adaptation supervisée d'un modèle d'OCR français à des lignes manuscrites améliore-t-elle la transcription de manuscrits tenus à l'écart ? Un flou et une baisse de contraste appliqués à une partie des exemples aident-ils sur les mêmes manuscrits ?

## Données et protocole

- Source [CATMuS Modern](https://huggingface.co/datasets/CATMuS/modern), révision `a23ea5136db7512c1d9ef08698aac8335c3e3be0`, licence déclarée CC BY 4.0. Utilisation et entraînement locaux. Les images, transcriptions, poids obtenus et sorties restent dans `data/private/rs003`.
- Huit fichiers d'entraînement et quatre de test français manuscrits, choisis par taille croissante pour contenir le téléchargement. Échantillonnage plafonné à 150 lignes par fichier d'entraînement et 100 lignes par fichier de test, graine 226. Ce choix ne cherche pas à représenter la distribution des fonds français ni burkinabè.
- 570 paires préparées par condition, issues de huit cotes. 268 lignes test issues de quatre cotes distinctes. Aucun recoupement de cote ou de hash d'image d'origine. Trois chaînes normalisées se répètent entre les ensembles. Le contrôle ne permet pas d'établir l'indépendance de tous les scribes.
- Le même réseau LSTM français flottant, provenant de tessdata_best, initialise les deux adaptations. Images en niveaux de gris, hauteur de 64 pixels. Dans la condition augmentée, une ligne sur deux reçoit un flou gaussien de rayon 1,2 et un facteur de contraste de 0,55. Le texte reste identique et l'ordre des fichiers est apparié.
- Tesseract 5.3.4, mode ligne brute 13, 1500 itérations demandées par condition, argument de taux d'apprentissage 0,0001. La limite d'itérations ne correspond ni à un nombre de lignes distinctes ni à un nombre d'époques. Les journaux d'entraînement gardent les exemples rejetés par le jeu de caractères du modèle.
- Évaluation identique pour les trois modèles sur les images test d'origine redimensionnées, avec références CATMuS. CER et WER sont pondérés par les dénominateurs micro-agrégés. Les erreurs d'exécution sont distinguées des sorties vides et un score sur les succès communs permet la comparaison.

## Reproduction

Utiliser une copie de travail avec un dossier de résultats neuf pour éviter de réutiliser un ancien fichier ou checkpoint. Depuis la racine de Hakili :

```sh
mkdir -p data/private/rs003
d=data/private/rs003
rev=a23ea5136db7512c1d9ef08698aac8335c3e3be0
for split in train test; do
  curl -fsSL "https://huggingface.co/api/datasets/CATMuS/modern/tree/$rev/data/$split" \
    -o "$d/$split-tree.json"
done
base=e12c65a915945e4c28e237a9b52bc4a8f39a0cec
curl -fsSL "https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/$base/fra.traineddata" -o "$d/fra.traineddata"
printf '907743d98915c91a3906dfbf6e48b97598346698fe53aaa797e1a064ffcac913  %s/fra.traineddata\n' "$d" | sha256sum -c -
python research/prepare_rs003.py
sh research/train_rs003.sh
python research/evaluate_rs003.py
```

La préparation utilise la configuration système `lstm.train`, à localiser avec `TESSDATA_SOURCE` si elle est installée ailleurs. Elle produit des fichiers de boîtes à l'échelle de la ligne. Ces coordonnées indiquent la région d'apprentissage, sans annotation visuelle caractère par caractère. Les listes d'entraînement, le manifeste, les checkpoints, les journaux et les prédictions par ligne sont conservés sous le dossier privé. Le notebook de baseline affiche les scores agrégés et par cote.

## Résultats

Les trois modèles ont traité les 268 lignes, soit 9 738 caractères et 1 743 mots de référence. Les 804 reconnaissances sur images d'origine ont réussi. Le second passage applique la même transformation de flou et de contraste aux images test et conserve leurs références. Il mesure le transfert vers cette dégradation précise et ne simule pas à lui seul une archive vieillie.

| Modèle | CER original | WER original | CER dégradé | WER dégradé |
| --- | ---: | ---: | ---: | ---: |
| Tesseract français de départ | 67,65 % | 106,31 % | 67,32 % | 106,71 % |
| Adapté sur lignes originales | **46,78 %** | 91,80 % | 45,58 % | 92,89 % |
| Adapté avec augmentation | 47,32 % | **89,62 %** | **44,94 %** | **90,13 %** |

L'adaptation sur lignes originales réduit le CER de **20,88 points** et améliore chacune des quatre cotes. La cote de Bâle conserve 74,41 % de CER après adaptation. L'augmentation réduit de 0,65 point le CER sur le test transformé, mais le hausse de 0,54 point sur les originaux. Le WER baisse dans les deux conditions. Un seul entraînement par condition et quatre cotes ne justifient pas une conclusion générale sur la robustesse. Un WER supérieur à 100 % est possible quand la somme des insertions, substitutions et suppressions dépasse le nombre de mots de référence.

Les deux journaux terminent à 1 500 selon le compteur de limite du formateur, avec la même ligne de compteurs 1457/1500/1704 et un ratio de saut affiché de 13,6 %. Chacun signale 66 transcriptions distinctes impossibles à encoder. Le caractère `^` présent dans la notation d'abréviation apparaît sur 64 lignes d'entraînement et 14 lignes test. Les 570 fichiers préparés par condition ne sont donc pas tous des cibles utilisables. Il faut décider, avant le prochain entraînement, si la convention diplomatique doit être encodée par le modèle ou représentée séparément. Supprimer silencieusement ces signes fausserait la définition de la tâche.

```sh
python research/evaluate_rs003.py --degraded
```

Scores par cote, sorties par ligne, listes d'entraînement, images et modèles exportés sont dans `data/private/rs003`. On a reproduit l'acquisition, la préparation de cibles, l'adaptation et l'évaluation tenue à l'écart pour un reconnaisseur de lignes. La génération de pages dans le style de Soma-Sim, l'entraînement d'un modèle de mise en page et le GRPO demeurent distincts de ce résultat.

## Compare handwriting models

Open [JupyterLab](http://127.0.0.1:8888/lab) and the private copy
`data/private/compare-handwriting-models.ipynb`. The first cells let you select a held-out
line or upload an image or PDF, choose a page and crop, and see the predictions
beside the original and any reference. Use Tesseract PSM 13 for a single line
or PSM 6 for a uniform text block. These checkpoints were evaluated on
pre-segmented lines. Results on full pages also depend on segmentation.

The same comparison is available from the terminal:

```sh
python research/inspect_rs003.py data/private/rs003/test/00100.png
tesseract my-line.png stdout --tessdata-dir data/private/rs003 -l clean-adapt --psm 13
tesseract my-line.png stdout --tessdata-dir data/private/rs003 -l augmented-adapt --psm 13
```

The original weight is `fra.traineddata`. The two exported weights are
`clean-adapt.traineddata` and `augmented-adapt.traineddata` in the same directory.
Each contains a complete Tesseract recognizer and can be copied to a local
tessdata directory. The notebook chart plots the trainer's BCER and BWER
against its iteration counter. Those curves describe training, while the CER
and WER table above describes held-out evaluation.

## Why 66 labels were rejected

In each condition, 198 rejection events join to 66 distinct labels and 66
manifest rows, with no unmatched label. The same 66 targets failed in both arms.
64 contain the CATMuS editorial caret `^`; the other two contain
`⟦⟧` markup. The corresponding bytes appear in the encoder's failure logs.
The original images, transcriptions and logs are preserved. Run
`python research/inspect_rs003.py` for the complete local audit or change the
rejection index in the private notebook to inspect the source line and label.

Two designs remain worth comparing. First, retain the diplomatic transcription
and extend the model's output alphabet and recoder to encode these symbols.
Second, train a visible-text target and preserve editorial markup as linked
annotations. Freeze an evaluation set containing the marked cases and report
both visual-text accuracy and markup fidelity. The current experiments retain
the original test references and measure the model with its original alphabet.
Neither proposed encoding was trained in this run.

## Download the trained models

Both adapted checkpoints are on [Hugging Face at a verified revision](https://huggingface.co/Y7-Labs/hakili-french-handwriting/tree/11c7957c260d087294c3ea06121a637e2caa3d7e).
The base weights are Apache 2.0. The CATMuS project card and the three
contributing dataset repositories declare CC BY 4.0. The model card lists
each of the eight training shelfmarks and links the upstream projects.
The public release contains the modified weights, the Apache license, the
model card with aggregate results, and checksums. Archive scans and
transcriptions remain local and their source conditions continue to apply.
Both exported weights were verified by checksum and ran OCR after an
unauthenticated download.
