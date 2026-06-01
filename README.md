# Document QA MCP Server

This project is a local MCP server that answers questions over a small set of PDF documents.

## Project Structure

```text
.
├── answerer.py
├── ingest.py
├── retrieval.py
├── server.py
├── requirements.txt
└── data/
    └── *.pdf
```

## Setup Instructions

### Prerequisites
- Python 3.10+

### 1. Install And Start Ollama

Install Ollama using the official instructions:

- [Ollama documentation](https://docs.ollama.com/)

Once Ollama is installed, start the local Ollama server. On many local installs, Ollama runs as a background app automatically. If it is not already running, start it with:

```bash
ollama serve
```

In a new terminal window, pull the model used by this project:

```bash
ollama pull mistral:instruct
```

You can verify the model is available with:

```bash
ollama list
```

### 2. Put PDFs In The Data Directory

Create a `data` directory in the repo:

```bash
cd /path/to/repo
mkdir -p data
```

Place your PDFs in this `data` directory.

### 3. Create A Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 5. Connect An MCP Client

Use any MCP-compatible client that can launch a local Python server over `stdio`.

Configure the client to run:

```bash
.venv/bin/python server.py
```

If the client supports setting a working directory, use the repository root.

You can also run the same command manually for local debugging:

```bash
source .venv/bin/activate
python server.py
```

## Architecture Overview

The system is structured in two phases: a startup phase that prepares the document index once, and a retrieval phase that runs for each question.

### Startup Phase

1. `server.py` starts the FastMCP server and initializes shared global objects during the FastMCP lifespan hook.
2. `ingest.py` scans the `data/` directory, parses each PDF with `PyMuPDF`, and extracts text page by page.
3. `ingest.py` splits each page into overlapping chunks of 1000 characters with 150 characters of overlap.
4. `retrieval.py` embeds all chunks with the local `all-MiniLM-L6-v2` model.
5. `retrieval.py` builds an in-memory Chroma collection from those chunk embeddings and stores the retrieval index for later use.
6. `server.py` initializes the Ollama-backed answerer using the `mistral:instruct` model.

### Retrieval Phase

1. An MCP client calls the `query_documents` tool with a natural-language question.
2. `retrieval.py` embeds the incoming question using the same local embedding model used for the document chunks.
3. `retrieval.py` queries Chroma for a larger candidate set than the final `k` value.
4. `retrieval.py` applies a diversification step so that a single document cannot dominate the evidence set; it limits how many chunks come from each document before selecting the final top `k` results.
5. `answerer.py` formats the selected evidence with citation IDs, document names, page numbers, and chunk text, then sends that prompt to Ollama.
6. The Ollama model generates a grounded answer plus citation IDs.
7. `answerer.py` maps the returned citation IDs back to the original evidence and produces a final structured response with the answer and human-readable citations.

## Tool Documentation

### `query_documents`

Description:

Answers a natural-language question using the indexed PDF documents. The tool retrieves relevant chunks from the local vector index, sends the selected evidence to the Ollama-backed answerer, and returns a grounded answer with citations.

#### Inputs:

- `question: str`
- `k: int = 5`

#### Output:

Returns a JSON object with an answer string and a citations array.

Example:
```json
{
  "answer": "This is a relevant answer for the user input question [1][2].",
  "citations": [
    {
      "citation_id": "1",
      "document_name": "doc_a.pdf",
      "page_number": 3,
      "quote": "Relevant quoted chunk text from the retrieved evidence."
    },
    {
      "citation_id": "2",
      "document_name": "doc_b.pdf",
      "page_number": 6,
      "quote": "Another relevant quoted chunk text from the retrieved evidence."
    }
  ]
}
```

#### Example queries:

- `What is the primary challenge addressed by the XYZ system?`
- `What are the main evaluation methods described across the documents?`

## Vibe Coding

I used Codex as my primary AI coding assistant while building this take-home. I used it mainly as a paired design and implementation tool: to break the system into clear modules, explore tradeoffs, refine behavior, and speed up implementation and documentation drafting.

I initially prompted the AI to give a high-level plan for the overall system. After that, I focused on each component one by one and used AI to generate first-pass implementations, discuss tradeoffs and implications of alternative approaches. I then chose the specific approach I wanted to implement. For example, I narrowed the design to a simpler structure with ingest.py, retrieval.py, answerer.py, and server.py, and explicitly constrained choices such as using PyMuPDF, Chroma, etc. What worked well was giving concrete boundaries, working iteratively, and asking for targeted changes to one concern at a time, such as improving multi-document retrieval. What worked less well was giving vague and broad tasks, as this led to the generation of code which was unnecessary or more complex than required. I had to override it when the generated code no longer matched the design decisions or when the behavior was not aligned with the assignment requirements. Thus, the AI was most effective as an accelerator and thought partner, but I still needed to make the final architectural decisions, validate the implementation and tighten the code to match the assignment requirements.

I see AI tooling as a productivity multiplier in software engineering, especially for planning, scaffolding, refactoring, and documentation. It helps speed up iteration and makes it easier to explore alternatives, but it does not replace the need for engineering judgment. The engineer is still responsible for validating requirements, making architectural decisions, testing behavior and ensuring the final system is correct.