# Soma-1X Lite and model specialization

Amini publishes a roughly 2.2B-parameter vision-language checkpoint based on Qwen3.5-2B. It generates ordered semantic blocks with normalized coordinates, including tables in HTML and equations in LaTeX. Official Transformers and GGUF formats are exports of the same checkpoint.

Amini describes supervised fine-tuning on structured document examples followed by GRPO with verifiable rewards. Soma-Sim generates synthetic documents and precise annotations, allowing failures to inform targeted data generation. This suggests a study sequence for Hakili: identify failures on held-out documents, build targeted synthetic cases to isolate them, test preprocessing and selective retries, then check whether an adaptation generalizes across writers and archives. The public description does not provide a complete training dataset or reward implementation.

Amini reports 84.7 on olmOCR-Bench, 84.37 on OmniParse-Bench single-pass and 86.53 multi-pass, and 2.90% mean character error across an internal ten-language set. These are vendor results under their evaluation protocols. Earlier CPU observations outside Hakili only informed runtime selection.

- [Native model card](https://huggingface.co/AminiTech/Soma-1X-lite)
- [GGUF model card](https://huggingface.co/AminiTech/Soma-1X-lite-GGUF)
- [Amini methodology and evaluation](https://www.amini.ai/blog-post/introducing-soma-1x-lite-a-2b-model-for-document-intelligence)
