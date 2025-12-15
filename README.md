# RAG System with LangChain

## Installation

Install all required dependencies:

```bash
pip install -U langchain langchain-core
pip install langchain-openai langchain-community langchain-text-splitters
pip install python-dotenv 
pip install chromadb pypdf
pip install langchain_chroma
```


## Setup

1. Create a `.env` file in the root directory with your OpenAI API key:
```
OPENAI_API_KEY=your-api-key-here
```

2. Place your PDF file in the `data/` folder (e.g., `data/HR_Support_Desk_KnowledgeBase.pdf`)

## Project Structure
### 1. ingestion.py  
Ingests PDF documents into the vector database with metadata enrichment:
- Uses ChromaDB as the vector database
- Loads PDF files from `data/` folder
- Implements chunking strategy (chunk_size=1000, chunk_overlap=200)
- Uses OpenAI's `text-embedding-3-small` model
- Stores vector embeddings with metadata (document name, category, department, page number)

**Run ingestion:**
```bash
python3 ingestion.py
```

This will create a `chroma_store/` directory with the vector database.

### 2. retrieve.py 
Retrieval system for querying the RAG system:
- Connects to the ChromaDB vector store
- Retrieves top-k relevant chunks (k=4)
- Formats context with metadata (document name, page numbers)
- Uses GPT-4o-mini to generate answers with citations
- Returns contextualized responses based on retrieved documents

**Run retrieval:**
```bash
python3 retrieve.py
```




