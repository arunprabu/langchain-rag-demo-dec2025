from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

PERSIST_DIR = "chroma_store"

# 1) Recreate the vectorstore pointing to same directory/collection
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectordb = Chroma(
    collection_name="rag-pdf",
    embedding_function=embeddings,
    persist_directory=PERSIST_DIR,
)

retriever = vectordb.as_retriever(search_kwargs={"k": 4})
# To filter by metadata: retriever = vectordb.as_retriever(search_kwargs={"k": 4, "filter": {"category": "HR Policy"}})

# 2) Build RAG chain: retrieve → format context → LLM
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful assistant. Use the given context to answer the user's question. "
            "If the answer is not in the context, say you don't know. "
            "When possible, cite the source document and page number in your answer.",
        ),
        (
            "human",
            "Context:\n{context}\n\nQuestion: {question}"
        ),
    ]
)

llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0.1)
parser = StrOutputParser()


def format_docs(docs):
    """Format documents with metadata for better context."""
    formatted = []
    for d in docs:
        source_info = f"[Source: {d.metadata.get('document_name', 'Unknown')}, Page {d.metadata.get('page', 'N/A')}]"
        formatted.append(f"{source_info}\n{d.page_content}")
    return "\n\n---\n\n".join(formatted)


from langchain_core.runnables import RunnablePassthrough

rag_chain = (
    {
        "context": lambda x: format_docs(retriever.invoke(x["question"])),
        "question": lambda x: x["question"]
    }
    | prompt
    | llm
    | parser
)


if __name__ == "__main__":
    user_question = "Summarize the main idea of this PDF in 3 bullet points."
    answer = rag_chain.invoke({"question": user_question})
    print(answer)
