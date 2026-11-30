
# Apple Financial Intelligence Agent

An intelligent financial document analysis application that combines semantic search, financial data extraction, automated calculations, and LangGraph-based agent orchestration.

Originally developed as a university project and redesigned into a modular AI engineering application with an interactive web dashboard, automated reporting, and unit testing.

## Features

- Automated financial PDF discovery and validation
- PDF text extraction with source metadata
- Overlapping text chunking
- Sentence Transformer embeddings
- Semantic search using FAISS
- Persistent vector indexing
- Financial table extraction and validation
- Revenue growth calculations
- Product and service revenue ranking
- Rule-based question classification
- LangGraph agent orchestration
- Source document citations
- Interactive Streamlit dashboard
- Financial charts and visualizations
- Automated PDF report generation
- Automated unit testing
- Docker and Docker Compose configuration

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Document Processing | PyMuPDF |
| Machine Learning | Sentence Transformers, PyTorch |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | FAISS |
| Agent Orchestration | LangGraph |
| Data Processing | NumPy, Pandas |
| Visualization | Matplotlib |
| Web Interface | Streamlit |
| PDF Generation | ReportLab |
| Testing | unittest |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |

## Application Screenshots

### Financial Overview Dashboard

![Financial Dashboard](assets/dashboard.png)

### Interactive Financial Agent

![Agent Analysis](assets/agent-analysis.png)

### PDF Report Generation

![Report Export](assets/report-export.png)

## System Architecture

```mermaid
flowchart TD
    A[Apple Financial PDFs] --> B[PDF Loader]
    B --> C[Text Chunking]
    C --> D[Sentence Transformer]
    D --> E[FAISS Vector Index]

    A --> F[Financial Table Parser]
    F --> G[Financial Data Validation]

    Q[User Question] --> H[LangGraph Planner]
    E --> I[Semantic Retrieval]
    H --> I
    I --> J[Financial Calculations]
    G --> J
    J --> K[Report Generation]
    K --> H
    H --> L[Final Answer]
    L --> M[Streamlit Dashboard]
    L --> N[PDF Report]
```

## Agent Workflow

The application uses a deterministic planner to execute three main actions:

1. RETRIEVE - Classify the question and retrieve relevant document passages.
2. CALCULATE - Perform validated financial calculations.
3. REPORT - Generate a readable answer with source citations.

The planner evaluates completed actions and terminates the workflow when all required steps are completed.

## Project Structure

```text
apple-financial-analysis-agent/
|
|-- financial_agent/
|   |-- __init__.py
|   |-- config.py
|   |-- pdf_loader.py
|   |-- chunking.py
|   |-- retrieval.py
|   |-- financial_parser.py
|   |-- calculations.py
|   |-- classifier.py
|   |-- state.py
|   |-- planner.py
|   |-- nodes.py
|   |-- workflow.py
|   |-- reporting.py
|   |-- charts.py
|   |-- pdf_report.py
|
|-- assets/
|-- data/
|-- notebooks/
|-- reports/
|-- tests/
|
|-- app.py
|-- main.py
|-- requirements.txt
|-- Dockerfile
|-- compose.yaml
|-- .dockerignore
|-- .gitignore
|-- README.md
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/HashniKavindhya/apple-financial-analysis-agent.git
cd apple-financial-analysis-agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Prepare Financial Documents

Download Apple's Form 10-K annual reports from:

https://investor.apple.com/sec-filings/default.aspx

Place the required PDFs inside the data directory:

```text
data/
    Apple_2023.pdf
    Apple_2024.pdf
    Apple_2025.pdf
```

The input financial PDFs are not included in the repository.

## Running the Application

### Streamlit Web Application

```bash
python -m streamlit run app.py
```

Open:

http://localhost:8501

### Command-Line Application

```bash
python main.py
```

Enter financial questions through the terminal.

Type `export` to generate a PDF report.

Type `exit` to close the application.

## Example Questions

- Compare total revenue between 2023 and 2025.
- Compare iPhone revenue between 2023 and 2025.
- How did Services revenue grow between 2023 and 2025?
- Which product generated the most revenue in 2025?

## Docker

Docker configuration is included for containerized execution.

Ensure Docker Desktop is running and the required financial PDFs are available.

Update the model cache path in compose.yaml to match your local environment.

```bash
docker compose build
docker compose up -d
```

Open http://localhost:8501.

Stop the container:

```bash
docker compose down
```

Docker build and container verification are currently pending.

## Automated Testing

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

The test suite includes 26 tests covering:

- Text chunking
- Input validation
- Metadata preservation
- Semantic retrieval
- Financial calculations
- Question classification
- Agent workflow execution

## Engineering Concepts Demonstrated

- Modular software architecture
- Object-oriented programming
- Semantic information retrieval
- Vector embeddings
- Vector index persistence
- Agent state management
- Conditional workflow routing
- Exception handling
- Dependency injection
- Unit testing and mocking
- Interactive web development
- Container configuration

## Limitations

- Currently supports Apple financial documents.
- Supported fiscal years are 2023, 2024, and 2025.
- Question classification and planning are rule-based.
- Financial answers use deterministic calculations rather than a generative LLM.
- Financial extraction depends on the supported document layout.

## Future Improvements

- Multi-company financial document analysis
- LLM-based intent classification
- Retrieval-Augmented Generation (RAG)
- Advanced retrieval evaluation
- Generalized financial table extraction
- REST API integration
- Cloud deployment

## Author

**Hashni Kavindhya**

Computer Science Undergraduate

University of Peradeniya, Sri Lanka

GitHub: https://github.com/HashniKavindhya

## Disclaimer

This project is developed for educational and analytical purposes. It does not provide investment advice.
