<img src="https://raw.githubusercontent.com/latincy/latincy-dashboard/main/assets/latincy-dashboard-logo.jpg" alt="LatinCy Dashboard" width="400">

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/latincy/latincy-dashboard/blob/main/LICENSE)
[![Data: CC BY-SA 3.0](https://img.shields.io/badge/Data-CC%20BY--SA%203.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/3.0/)

**Web demos of the [LatinCy](https://huggingface.co/latincy) Latin NLP models and tools.**

FastAPI dashboard for exploring features of the [LatinCy](https://huggingface.co/latincy) `la_core_web_lg` model. A single shared model instance backs every demo.

Live at [dashboard.exploratoryphilology.org](https://dashboard.exploratoryphilology.org)

## Demos

- **Parsing** — UD/CoNLL-U column output (form, lemma, UPOS, XPOS, feats, head, deprel), with TSV/CSV/JSON/CoNLL-U export
- **Sentence Segmentation** — Segment paragraphs into sentences with text export
- **Named Entity Recognition** — Highlight people, places, and groups (PER, LOC, NORP)
- **Dependency Trees** — Visualize grammatical structure with displaCy
- **Custom Labels** — Visualize tokens covered by the [DCC Core Latin Vocabulary](https://dcc.dickinson.edu/latin-core-list1)
- **Vocab Builder** — Glossed, citation-form vocabulary lists via `latincy-vocab` + `latincy-lexicon`
- **Exercises** (beta) — Interactive exercises from a passage via [`latincy-learn`](https://github.com/latincy/latincy-learn), with a downloadable exercise bank (JSON)
- **U/V Normalizer** — Rule-based classical U/V spelling normalization

Written by [diyclassics](https://github.com/diyclassics). April 2023, updated December 2026.

## Credits

<!-- credits:start (generated from the LatinCy resource catalog; do not edit by hand) -->
| Source | Rights holder | License | Use |
|---|---|---|---|
| [DCC Latin Core Vocabulary](https://dcc.dickinson.edu/latin-core-list1) | Dickinson College Commentaries | CC BY-SA 3.0 | included |
<!-- credits:end -->

## Citation

See [CITATION.cff](https://github.com/latincy/latincy-dashboard/blob/main/CITATION.cff).

## License

Code: MIT ([LICENSE](https://github.com/latincy/latincy-dashboard/blob/main/LICENSE)). The DCC Core Vocabulary lemma set (`parser_app/dcc_helpers.py`): [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), from [Dickinson College Commentaries](https://dcc.dickinson.edu/vocab/core-vocabulary).
