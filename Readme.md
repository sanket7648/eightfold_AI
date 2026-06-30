# Eightfold Candidate Profile Transformer

A robust data engineering pipeline designed to ingest candidate data from structured (CSV) and unstructured (PDF) sources. It normalizes messy fields, resolves conflicts using a confidence-based merge policy, and dynamically reshapes the final output using a runtime configuration layer.

## Setup & Installation

1. Clone this repository.
2. Ensure you have Python 3.8+ installed.
3. Install the required dependencies:

   pip install -r requirements.txt

# How to Run (CLI)
The pipeline exposes a clean command-line interface. You can pass a structured CSV, an unstructured PDF, and a runtime configuration JSON.

# Run the end-to-end pipeline:

python main.py --csv sample.csv --pdf sample.pdf --config config.json

# Architecture & Design Decisions

The system is broken down into modular, single-responsibility components:

Extraction (extract.py): Ingests raw data from CSVs and PDFs, mapping them to a loose internal base schema.

Normalization (normalize.py): Enforces data integrity.

Example (Robustness): Phones are rigorously validated against the E.164 standard using the phonenumbers library. Invalid or local-only numbers (like "555-0199") gracefully degrade to null rather than crashing the pipeline or polluting downstream systems.

Skills are canonicalized by stripping special characters and converting to lowercase.

Merging (merge.py): Records are merged using a confidence-scoring system. Different sources are assigned base weights (e.g., Resumes have higher confidence for skills; CSVs for contact info). The pipeline selects the value with the highest confidence and logs the exact decision path in the provenance array.

Projection / The Twist (project.py): The projection layer sits completely separate from the core canonical engine. It dynamically maps internal paths to the requested output schema and applies the on_missing logic at runtime, ensuring the core engine never has to worry about the final UI or API output shape.

# Assumptions & Descoped Items

PDF Extraction Assumption: To ensure this repository is immediately runnable for evaluators without requiring paid API keys (like OpenAI or Anthropic), the PDF extraction logic utilizes a simplified text-parsing rule set rather than a live LLM call. In a production environment, extract.py would pass the raw PyMuPDF text to an LLM for structured JSON extraction.

Descoped for Time: Advanced cross-record entity resolution (e.g., fuzzy matching "Jane Doe" and "J. Doe" across different files without a shared matching email constraint) was left out to prioritize building a robust, fault-tolerant core pipeline.