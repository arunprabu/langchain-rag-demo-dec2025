from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage

PERSIST_DIR = "chroma_store"

# Load the vectorstore
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectordb = Chroma(
    collection_name="hr-rag",
    embedding_function=embeddings,
    persist_directory=PERSIST_DIR,
)

retriever = vectordb.as_retriever(search_kwargs={"k": 4})

# Chatbot prompt with conversation history
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an HR assistant chatbot. Use the given context to answer the user's question. "
            "If the answer is not in the context, say you don't know. "
            "When possible, cite the source document and page number in your answer. "
            "Be conversational and helpful."
        ),
        ("placeholder", "{chat_history}"),
        (
            "human",
            "Context:\n{context}\n\nQuestion: {question}"
        ),
    ]
)

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
parser = StrOutputParser()


def format_docs(docs):
    """Format documents with metadata for better context."""
    formatted = []
    for d in docs:
        source_info = f"[Source: {d.metadata.get('document_name', 'Unknown')}, Page {d.metadata.get('page', 'N/A')}]"
        formatted.append(f"{source_info}\n{d.page_content}")
    return "\n\n---\n\n".join(formatted)


def show_sources(docs):
    """Display the source documents being used."""
    print("\n📚 Sources used:")
    seen = set()
    for d in docs:
        source = f"{d.metadata.get('document_name', 'Unknown')} - Page {d.metadata.get('page', 'N/A')}"
        if source not in seen:
            print(f"  • {source}")
            seen.add(source)
    print()


def chat():
    """Interactive chatbot loop."""
    chat_history = []
    
    print("=" * 70)
    print("🤖 HR Support Chatbot - Powered by RAG")
    print("=" * 70)
    print("Ask me anything about HR policies, procedures, and guidelines!")
    print("Type 'exit', 'quit', or 'bye' to end the conversation.\n")
    
    while True:
        # Get user input
        user_question = input("You: ").strip()
        
        # Check for exit commands
        if user_question.lower() in ['exit', 'quit', 'bye', 'q']:
            print("\n👋 Goodbye! Have a great day!")
            break
        
        if not user_question:
            continue
        
        try:
            # Retrieve relevant documents
            docs = retriever.invoke(user_question)
            context = format_docs(docs)
            
            # Build the chain with history
            chain = prompt | llm | parser
            
            # Get response
            print("\n🤖 Assistant: ", end="", flush=True)
            response = chain.invoke({
                "context": context,
                "question": user_question,
                "chat_history": chat_history
            })
            print(response)
            
            # Show sources
            show_sources(docs)
            
            # Update chat history (keep last 6 messages for context)
            chat_history.append(HumanMessage(content=user_question))
            chat_history.append(AIMessage(content=response))
            if len(chat_history) > 6:
                chat_history = chat_history[-6:]
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye! Have a great day!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again.\n")


if __name__ == "__main__":
    chat()
