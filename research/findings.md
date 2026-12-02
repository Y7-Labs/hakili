# RS-001 initial findings

These are Hakili measurements from pinned Soma Q8 and the F16 projector, using llama.cpp b12910 on CPU with six threads. See the raw responses, per-run configuration, exact manifest snapshots and scores under `results/`.

| Evidence | Initial observation |
| --- | --- |
| S01 clean and blur | Both had 1.10% CER and 3.45% WER. Soma read “classeurs” as “classes” on both. The shared error is present on the clean page. |
| Two lines from a medieval Castilian manuscript | CER 26.32% and 25.00%. The model produced substantial substitutions in both lines. |
| Two lines from a later-period English letter | CER 4.00% and 0%. The only error was capitalization. |
| German archival printed line | CER 0%. |
| Synthetic mixed-layout page | CER 0%, correct reading order and exact table cells. Soma labeled the footer as a heading. |

The first CPU run ended during a server shutdown. Fading and rotation produced request errors during that run. They are preserved as operational failures without OCR scores. Later requests for those images belong to the continuation run.

## Cache and resource measurements

The table request with caching disabled took 42.30 s with 0 cached tokens. The first and repeated cache-enabled requests took 11.42 s and 11.93 s, both using 1,390 cached tokens. The first cache-enabled request followed the earlier table test on the same server. Both timings represent a populated cache. This is a single-page comparison without replicate statistics.

Server RSS snapshots for the six archival and table requests were about 2.90–2.96 GiB. This is process resident memory sampled after each request. It includes shared pages and does not measure the peak.

## Implications

Prioritize independent transcription references for local handwriting and explicit layout annotations. The medieval errors justify investigating transcription conventions, crop scale and whether page context helps. The table demonstrates the value of scoring cells and block labels separately. The shared print error warrants a repeat on independent documents before attributing it to degradation or proposing adaptation.

Authentic input currently consists of line crops from a few external sources. This pilot cannot estimate performance on full Burkinabè pages, natural local degradation or any national language. Published Amini metrics use different data and methods. Docker execution remains unverified on this host.

## Completed controlled degradation experiment

All 18 controlled images eventually returned valid parses without cache usage. S01 kept the same error under all six conditions (1.10% CER). S02 had exact transcription under all six conditions. S03 had 4.52% CER and 21.21% WER under all six conditions. Soma preserved **zero of seven target codepoints** on every S03 image, including the clean original. It generated visually similar Greek letters or symbols. Equal CER masked differences in individual substitutions. This controlled result identifies glyph substitution for further study. It gives no estimate of performance on connected text in a Burkinabè language.

Across the entire corpus, 24/24 distinct images eventually returned valid uncached responses. Two interrupted requests and two cache-enabled table requests remain in the evidence. The repeat condition held the base documents and degradation levels fixed. A larger study needs independent samples with varied fonts, writers and sources.
