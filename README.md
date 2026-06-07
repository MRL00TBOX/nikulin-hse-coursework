# NIKULIN HSE Coursework — Agentic RAG for an HSE Applicant Chatbot

Course project (final stage). Higher School of Economics, Faculty of
Computer Science, Bachelor's Programme «Data Science and Business
Analytics». Group DSBA243, 2nd year. Student: Nikulin Maksim.
Supervisor: Andreeva Darya Alexandrovna, Senior Neural Network
Engineer, LLC «IT X5 Technologies».

This repository hosts the executable side of the project: the
ablation pipeline, the agentic LangGraph layer, the figure
generators, and the merged Jupyter notebook. The companion PDF
(`NIKULIN_HSE_COURSEWORK.pdf`) is the full report.

## What is in here

- `NIKULIN_HSE_COURSEWORK.ipynb` — the merged notebook covering
  Stage 1 baseline and the Stage 2 agentic pipeline end to end.
- `NIKULIN_HSE_COURSEWORK.pdf` — the rendered course report.
- `NIKULIN_HSE_COURSEWORK.tex` and `sections/*.tex` — the report
  sources used to produce the PDF.
- `build_pdf.py` — two-pass PDF builder; first pass renders, second
  pass injects measured page numbers into the TOC.
- `figures/make_figures.py` — generates the 10 figures used in the
  report.
- `references.bib` — bibliography in BibTeX form (22 sources).

## Reproducing the report PDF

```
pip install matplotlib pandas
python figures/make_figures.py
python build_pdf.py
```

The PDF builder needs a Chrome or Edge install for the headless
rendering step; paths to those binaries are configured at the top
of `build_pdf.py`.

## Reproducing the experiments

The full retrieval and RAGAS pipeline expects an Ollama server with
`qwen2.5:7b-instruct` pulled, plus the package list in the report.
With those in place:

```
ollama pull qwen2.5:7b-instruct
python -m experiments.00_data_synthesis
python -m experiments.01_preprocessing
python -m experiments.02_chunking
python -m experiments.03_embedders
python -m experiments.04_reranker
python -m experiments.05_generation
python -m experiments.06_ragas_eval
python -m experiments.07_agentic_rag
```

Each step appends one row to `experiments/results/results.csv`,
which is the single source the report tables and figures read from.
