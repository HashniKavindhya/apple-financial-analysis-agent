# Apple Financial Document Analysis Agent

A Python and Google Colab project that analyzes Apple 2023–2025 Form 10-K reports, retrieves supporting evidence, performs exact financial calculations, and generates **one combined PDF report** answering three analysis questions.

> CSC3173 Artificial Intelligence — Programming Assignment 02. The design adapts a classroom Medical Document Agent. The planner is **rule-based** (not an LLM-driven autonomous planner).

## Features

- Document processing with **PyMuPDF** and provenance (year, filename, page)
- Meaning-based search using **Sentence Transformers** (`all-MiniLM-L6-v2`) and **FAISS**
- Financial value extraction from Apple product-category net sales tables with total checks
- Reliable Python tools for percentage change, absolute change, rankings and revenue shares
- **LangGraph** agent state, planner, conditional routing, iterative execution and `FINISH` condition
- A **single PDF report** with a summary, financial table, answers, embedded charts and supporting evidence

## Architecture

```text
Question -> Planner -> RETRIEVE -> Planner -> CALCULATE -> Planner
         -> REPORT -> Planner -> FINISH
```

The retrieval tool calls semantic search and uses validated values extracted from the source PDFs. Calculation operations use Python functions, not an LLM.

## Run in Google Colab

1. Open [`Apple_Financial_Document_Agent.ipynb`](Apple_Financial_Document_Agent.ipynb) in [Google Colab](https://colab.research.google.com/).
2. Run the cells **in order**. The first code cell installs the required packages.
3. When prompted, upload the **three supplied Apple Form 10-K PDFs** for fiscal years 2023, 2024 and 2025. Filenames must include their fiscal year.
4. Run the retrieval, calculation and agent sections. The notebook checks that parsed category sales add up to annual total net sales.
5. Execute the three required questions and run the combined-report section.
6. Download `Apple_Financial_Analysis_Complete_Report.pdf`.

The `reports/Example_Financial_Analysis_Report.pdf` is a sample generated using the supplied data. Run the notebook yourself to produce a fresh report from its agent results.

## Questions

1. How did Apple's total revenue change between 2023 and 2025?
2. Which product category contributed the most revenue in the latest year?
3. How did Apple's Services revenue grow between 2023 and 2025?

**Figures are expressed in USD millions** and should be checked against the source PDFs. The latest year in this project is fiscal **2025**, not the current calendar year.

## Technology

Python · Google Colab · LangGraph · Sentence Transformers · FAISS · PyMuPDF · Pandas · Matplotlib · ReportLab

## Limitations and responsible use

- The planner and intent recognition are **rule-based** and support a focused range of questions, not arbitrary financial analysis.
- PDF table extraction is tailored to the supplied Apple reports; other layouts may need a new parser.
- Semantic similarity ranks evidence passages but does not by itself verify financial values.
- The sample report is demonstrative, **not investment advice**.
- Original 10-K PDFs are not included in the repo; provide them when running the notebook.
- This repository is an academic project adapted from the in-class example.
