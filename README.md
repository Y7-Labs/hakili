# Hakili

**Y7 Labs / Research**
*Intelligence rooted in our realities.*

Applied AI research and model development grounded in African languages, knowledge and contexts, starting in Burkina Faso.

**GitHub description** — Applied AI research and model development grounded in African languages, knowledge, and realities.

Hakili is an independent applied AI research and engineering project. RS-001 studies Soma-1X Lite on clean, degraded and handwritten documents. Read the [research vision](research/vision.md), [Soma literature notes](research/soma.md), [corpus provenance](data/README.md) and [experimental protocol](research/rs001.md).

## Research roadmap

The [conceptual roadmap](research/roadmap.md) connects document recognition, structured data and future models. The [proposed MeMo study](research/memo-experiment.md) defines a bounded comparison of trained memory and document retrieval; it has not been executed. The [continuation note](research/next-session.md) preserves the research handoff and the next product-discovery steps for NOMA. Research does not block product maintenance.

## Reproduce RS-001

Run from the repository root. The inference process runs independently of the Conda environment.

```sh
conda env create -f environment.yml
conda activate hakili
python runtime/fetch-model.py
```

Linux x86-64 can use the [exact Conda lock](environment-linux-64.lock) with `conda create -n hakili --file environment-linux-64.lock`. For model serving, use the [runtime instructions](runtime/README.md). Start the native server in a separate terminal, then run:

```sh
python run.py results/my-run --runtime runtime/model.json
python evaluate.py results/my-run > results/my-run/scores.json
python run.py results/my-cache-run --runtime runtime/model.json --sample S01_clean --cache paired
python evaluate.py results/my-cache-run > results/my-cache-run/scores.json
python -m unittest discover -s tests -f
jupyter lab
```

Start with `notebooks/01-corpus.ipynb` and `notebooks/compare-handwriting-models.ipynb`. Supply `--pid SERVER_PID` on Linux to record server RSS snapshots. Each run gets a new output directory.
The [initial findings](research/findings.md) link the measured results to the study limitations.

## GitHub and Hugging Face

GitHub is the primary workspace for research documents, notebooks, code and reproducibility. The [Y7 Labs Hugging Face organization](https://huggingface.co/Y7-Labs) is the intended home for approved datasets, benchmarks and original checkpoints. Use `huggingface_hub` for pinned artifact acquisition and `datasets` for larger pinned datasets. Keep cards, manifests, scripts and provenance ready for review. Create private remote storage only for a concrete need and when the data terms permit it. Public release requires explicit approval.

## Interactive experiments

Start `./runtime/serve-native.sh` in one terminal. In another, run
`jupyter lab --no-browser --ip=127.0.0.1 --port=8888 --ServerApp.port_retries=0`
from the repository root with the Hakili environment active. Open
[local JupyterLab](http://127.0.0.1:8888/lab) and authenticate using the
token printed by Jupyter. Open `notebooks/03-experiment.ipynb` to run the demo
or upload a document into `data/private/`. PDF previews require Poppler's
`pdftoppm`. Soma readiness is at [port 8097](http://127.0.0.1:8097/health).

The public demo is an original synthetic fixture for validating the workflow.
The historical RS-001 corpus and raw outputs are retained locally. A fresh
checkout uses the public demo as its corpus inspection example.

Before working with private documents, copy the template with
`mkdir -p data/private && cp -n notebooks/03-experiment.ipynb data/private/`.
Open the ignored copy in JupyterLab. Notebook autosaves can contain images and
text as well as code. Treat saved runs as private.

## CATMuS archival OCR samples

The five attributed CATMuS line crops, reference transcriptions and source
metadata are available from the [pinned Hugging Face dataset revision](https://huggingface.co/datasets/Y7-Labs/hakili-catmus-ocr-samples/tree/b18be2576de7aa6241fa460ab2926ec48c701c69).
This subset covers archival line transcription. The synthetic RS-001 kit
and the historical raw inference outputs are retained locally.
## Compare handwriting models

Open [JupyterLab](http://127.0.0.1:8888/lab) and select
**Compare handwriting models** in the private copy of the baseline notebook at
`data/private/compare-handwriting-models.ipynb`. Choose one of 268 held-out manuscript lines
or upload an image or PDF and compare all three recognizers. The notebook also
shows the training curves and rejected annotations. For a new checkout, follow
the [training and model instructions](research/training-handwriting-recognizers.md#reproduction)
and copy `notebooks/compare-handwriting-models.ipynb` into `data/private/` before opening it.
Download the two experimental weights from the [verified Hugging Face release](https://huggingface.co/Y7-Labs/hakili-french-handwriting/tree/11c7957c260d087294c3ea06121a637e2caa3d7e).
