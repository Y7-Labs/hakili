# From reading pages to training document models

Hakili's controlled table and decree experiments expose target design choices. A number can be transcribed correctly in the wrong column. A one-digit error can resolve to a plausible but incorrect decree. A transcription benchmark should count these independently of summarization quality, and an evaluation on real sources should preserve the original data and provenance.

## What is reproducible from published systems

| System | Training target and supervision | What Hakili can reproduce |
| --- | --- | --- |
| **Soma-1X Lite** | Amini describes supervised fine-tuning of a Qwen3.5-based vision-language model to produce ordered semantic blocks with normalized bounding boxes. It followed with GRPO over verifiable transcription and structure properties. Soma-Sim creates documents with controlled layout, language and scan conditions and exact annotations. | The pinned inference checkpoint and its output format are available. The complete training mixture, Soma-Sim implementation and exact reward program are absent from the reviewed public description. |
| **olmOCR 2** | Ai2 supervised a vision-language model with page-level examples and then optimized synthetic page tests with GRPO. Tests check items such as text presence and order, relations among table cells and math. Multiple candidate completions are sampled for a prompt and compared by their test scores. | The paper, training code and data cards provide a concrete example of how synthetic HTML can supply reference tests without hand-labeling each rendered page. The SFT corpus and the synthetic RL corpus are separate. |
| **Donut** | An image encoder and autoregressive text decoder learn document representations without an upstream OCR engine. SynthDoG renders synthetic pages for pretraining. Task supervision uses serialized structured outputs. | The generator and training code illustrate how to produce aligned synthetic image–target pairs. Useful checks include font glyph coverage, reading order and schema validity after rendering. |
| **CATMuS and Tesseract** | Authentic line images pair with diplomatic transcription. A trained line recognizer accepts those pairs for supervised adaptation. | A CPU-scale experiment can measure adaptation on distinct archival units and test if controlled corruptions help. This covers text recognition of pre-segmented lines. |

[Amini technical notes](https://www.amini.ai/blog-post/introducing-soma-1x-lite-a-2b-model-for-document-intelligence) · [olmOCR 2 paper](https://arxiv.org/abs/2510.19817) · [Ai2 training code](https://github.com/allenai/olmocr/tree/main/olmocr/train) · [Donut and SynthDoG](https://github.com/clovaai/donut) · [CATMuS Modern](https://huggingface.co/datasets/CATMuS/modern) · [Tesseract training guide](https://tesseract-ocr.github.io/tessdoc/tess5/TrainingTesseract-5.html)

## Annotations and checks that transfer to Hakili

- Define the target before annotation. For HTR, retain original spelling and define the treatment of illegible text, abbreviations and Unicode. For full pages, annotate regions, their reading order, and boxes. For tables, preserve row and column associations, spans and units. Link public or private access conditions and archive identifiers separately.
- In a synthetic page generator, derive both the rendered image and reference from one source representation. Capture geometry after layout and transform boxes with the image. Deliberately generate cases that expose missing glyphs, swapped columns or false table structures. Calibrate synthetic damage on observations from real scans.
- In supervised adaptation the model learns from the target sequence. A verifiable reward instead scores candidate outputs and can detect a right value in the wrong cell or a broken output schema. Keep format, transcription and layout tests individually inspectable. A single aggregate can hide a failure, and a reward based on substring presence can be gamed by copying text into the wrong field.
- Hold out actual documents by source before generating variants. Report CER and WER with their denominators and per-document breakdown. Never split degraded derivatives of one image between training and test. For page models, report layout and relational accuracy independently of transcription. Report unsuccessful parses and failed executions separately.

## What the training logs add to the Soma comparison

The line experiment exposed a target-level failure before evaluation:
a recognizer trained with a fixed character set rejects editorial notation it
cannot encode. For a page VLM, the analogous check is to round-trip every
serialized target through the tokenizer and parser before training, then compare
the decoded Unicode and the document structure. Tokenizability by itself gives
no guarantee that a rendered glyph is legible or that a model will preserve it.
RS-001's synthetic glyph results and RS-003's rejected CATMuS labels therefore
call for separate checks.

Ai2's olmOCR 2 pipeline associates known synthetic HTML with unit tests and
scores multiple candidate outputs with those tests during GRPO. Amini describes
a similar separation of supervised document targets and verifiable rewards,
while leaving the exact reward implementation undisclosed. For Hakili's real
examples, a useful reward test checks a number against its row and column and a
decree reference against the identified field. A text-containment score alone
would miss both classes of error. Training-set reward checks and human-verified
held-out evaluation should use separate document sources and remain separately
reported. [Ai2 training implementation](https://github.com/allenai/olmocr/tree/main/olmocr/train) · [Amini technical report](https://www.amini.ai/blog-post/introducing-soma-1x-lite-a-2b-model-for-document-intelligence)

## Verify synthetic targets before GPU training

Use the existing evaluator to test whether a reference table catches the
errors that document OCR makes. A synthetic generator can retain the original
cell matrix as the reference, render that matrix, and generate deliberately
wrong candidates before expensive tuning. The controls below exercise the
same evaluator used by Hakili. They validate the check itself. They provide
no evidence of model improvement.

| Control | Expected outcome |
| --- | --- |
| Exact cells at the right coordinates | Exact-table check passes |
| Swap two numeric cells while keeping every token | Exact-table check fails |
| Break the XML or truncate the generation | Invalid status and no CER |

For an actual page-trained model, keep the image, target serialization and
test cases linked to a source seed. Audit encoding round trips, font coverage
and end-of-sequence handling before a training job. Split by document
template and underlying source before rendering variants. Reserve genuine
pages as a separate validation set. Amini describes that combination of
controlled generation, supervised targets and verifiable rewards.
[Methodology](https://www.amini.ai/blog-post/introducing-soma-1x-lite-a-2b-model-for-document-intelligence)

## Available GPU routes

- **This workstation.** PCI enumeration shows Intel Iris Xe and no NVIDIA
  device. CUDA is unavailable here. The current Tesseract LSTM experiment
  remains reproducible on CPU.
- **Kaggle Notebooks.** Kaggle lists T4 x2 after retiring P100. Account quota
  and live availability were not verified. Two 16 GB devices do not
  automatically provide one 32 GB allocation. Start with one-device fit and
  use only data cleared for cloud processing.
  [Kaggle accelerator announcement](https://www.kaggle.com/product-announcements/735239)
- **Hugging Face Jobs.** The hardware CLI listed one T4 16 GB at $0.40/h,
  one L4 24 GB at $0.80/h, and one A100 80 GB at $2.50/h on 2 December 2026.
  Prices are listed rates, before any other charges. No job was started.
  [Hugging Face Jobs pricing](https://huggingface.co/docs/hub/en/jobs-pricing)

Use the L4 as a paid fallback for a small supervised adapter fit check after
verifying tokenizer round trips. Log peak VRAM, step time, image size, and
allocation. Keep the existing CPU evaluator and held-out documents. A full
GRPO run generates multiple completions per page and needs its own measured
memory and throughput budget. The hardware list gives no evidence that it
will fit on a T4 or an L4.
