# Domain Intelligence RAG (Retrieval-Augmented Generation)

An autonomous web crawling, text extraction, document indexing, semantic search, and LLM intelligence analysis platform. This application crawls target domains, extracts clean text data, structures key company information (e.g., Company Name, Founders, Emails, Products), and leverages Google Gemini via LangChain to answer semantic queries.

## 🏗️ System Architecture

The following diagram illustrates the flow of data through the system:

```mermaid
flowchart TD
    User([User]) -->|Inputs Domain, Query & Datapoints| UI[Streamlit Frontend]
    UI -->|POST /analyze Request| API[FastAPI Backend]
    API -->|Triggers Pipeline| Orchestrator[Core Orchestrator]
    
    subgraph Core RAG Pipeline
        Orchestrator -->|1. URL| Crawler[Web Crawler]
        Crawler -->|HTML Pages| Extractor[Text Extractor]
        Extractor -->|Clean Documents + Emails| Splitter[Text Splitter]
        Splitter -->|Overlap Chunks| Retriever[Simple Retriever]
        Retriever -->|Semantic Filtering| Context[Context Generator]
        Context -->|Context + Query + Datapoints| Generator[Gemini LLM Generator]
    end
    
    Generator -->|JSON Response| Orchestrator
    Orchestrator -->|Results| API
    API -->|JSON Response| UI
    UI -->|Renders Interactive Dashboard| User
```

## 📁 Directory Structure

```text
domain_rag/
├── api/
│   └── main.py              # FastAPI application & entry point
├── config/
│   └── settings.py          # Configuration settings & dotenv loader
├── core/
│   ├── crawler.py           # Web crawler for fetching page contents
│   ├── extractor.py         # Extracts and cleans HTML text & emails
│   ├── splitter.py          # Splits text into overlapping chunks
│   ├── retriever.py         # Token overlap-based SimpleRetriever
│   ├── generator.py         # ChatGoogleGenerativeAI (Gemini) connector
│   └── orchestrator.py      # Core RAG pipeline coordinator
├── db/
│   └── chroma_db.py         # Chroma vector store setup (optional)
├── ui/
│   └── app.py               # Streamlit application UI
├── .env                     # Local environment variables
└── README.md                # Project documentation
```

## ⚙️ How It Works

1. **Streamlit UI (`ui/app.py`)**: Users configure the backend URL, enter a target domain, select desired data points (e.g., Company Name, Founders, Emails, Products, Address, Contact Numbers), and type a custom semantic prompt.
2. **FastAPI backend (`api/main.py`)**: Exposes a `/analyze` endpoint which parses user parameters and runs the core pipeline.
3. **Web Crawling (`core/crawler.py`)**: Recursively crawls web pages starting at the target domain up to `max_depth` (default: 2), limiting links to 5 per page to ensure fast execution.
4. **Data Extraction (`core/extractor.py`)**: Cleans crawled HTML by discarding script and style tags, extracts raw text, and searches for emails using regular expressions.
5. **Text Chunking (`core/splitter.py`)**: Segments long texts into overlapping blocks (`chunk_size=800`, `chunk_overlap=100`) to preserve context.
6. **Information Retrieval (`core/retriever.py`)**: Evaluates chunks using token overlap (keyword similarity) against the user query, selecting the top 5 relevant blocks. Note: An alternative vector-based store implementation using Chroma DB exists in `db/chroma_db.py` but is not currently wired to the active pipeline.
7. **LLM Generation (`core/generator.py`)**: Submits the filtered context, query, and expected data points to the Google Gemini model (`gemini-2.5-flash` / `gemini-3-pro-preview`) via LangChain to extract a structured JSON response.

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.9+
- A Google Gemini API Key

### 1. Clone & Navigate
```bash
cd domain_rag
```

### 2. Configure Environment Variables
Create or update the `.env` file in the root directory:
```env
GOOGLE_API_KEY="your-gemini-api-key-here"
GEMINI_MODEL="gemini-2.5-flash"
API_URL="http://localhost:8000"
```

### 3. Install Dependencies
Ensure you have the virtual environment activated:
```powershell
# On Windows PowerShell
.\venv\Scripts\Activate.ps1
```
Install the required packages:
```bash
pip install fastapi uvicorn streamlit requests httpx beautifulsoup4 langchain langchain-google-genai chromadb python-dotenv pydantic
```

## 🚀 Running the Project

To run the full stack, you need to start both the FastAPI backend and the Streamlit frontend.

### 1. Start the FastAPI Backend
From the root directory, run:
```bash
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```
The API documentation will be available at `http://127.0.0.1:8000/docs`.

### 2. Start the Streamlit UI
In a new terminal window (with the virtual environment activated), run:
```bash
streamlit run ui/app.py
```
The frontend dashboard will automatically open in your web browser at `http://localhost:8501`.

## 🌐 API Reference

### Analyze Domain
- **Endpoint**: `POST /analyze`
- **Payload**:
```json
{
  "domain": "https://example.com",
  "datapoints": ["Company Name", "Founders", "Emails"],
  "query": "What is the primary product of this company?"
}
```
- **Response**:
```json
{
  "result": {
    "Company Name": "Example Corp",
    "Founders": ["Jane Doe", "John Smith"],
    "Emails": ["contact@example.com"]
  }
}
```

## 💡 Code Notes & Future Enhancements
- **Settings Variable**: In `config/settings.py`, `GEMINI_MODEL` is declared but not imported in `core/generator.py`. Currently, `core/generator.py` falls back to `gemini-3-pro-preview` unless `GEMINI_MODEL` is explicitly set in your environment variables.
- **Vector DB Integration**: The pipeline currently uses a custom keyword overlap-based `SimpleRetriever`. You can easily switch to a semantic vector-based retriever by modifying the orchestrator to use the Chroma DB setup located in `db/chroma_db.py`.
