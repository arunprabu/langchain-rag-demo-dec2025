from dotenv import load_dotenv
load_dotenv()

import os
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_chroma import Chroma

PERSIST_DIR = "chroma_store"

def ingest_pdf(pdf_path: str):
    # 1) Load PDF into LangChain Documents
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()

    # 2) Enrich with metadata
    for doc in docs:
        doc.metadata.update({
            "document_name": "HR Support Desk Knowledge Base",
            "category": "HR Policy",
            "department": "Human Resources",
            "document_type": "Knowledge Base",
            "last_updated": "2026-12-15"
        })

    # 3) Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,  # token size approximation
        chunk_overlap=200, # token size approximation
    )
    chunks = splitter.split_documents(docs)

    # 4) Create embeddings
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    # 5) Create / update Chroma vector store (persisted on disk)
    vectordb = Chroma(
        collection_name="hr-rag", # is similar to table name in RDBMS (postgres etc)
        embedding_function=embeddings, 
        persist_directory=PERSIST_DIR,  # directory on disk where the DB will be persisted
    )
    vectordb.add_documents(chunks)

    print(f"Ingested {len(chunks)} chunks into Chroma at '{PERSIST_DIR}'")


if __name__ == "__main__":
    ingest_pdf("data/HR_Support_Desk_KnowledgeBase.pdf")  # replace with your PDF file