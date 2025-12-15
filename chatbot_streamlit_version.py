import streamlit as st
from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage

PERSIST_DIR = "chroma_store"

# Page configuration
st.set_page_config(
    page_title="HR Support Chatbot",
    page_icon="🤖",
    layout="centered"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .stChatMessage {
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .source-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_vectorstore():
    """Load the vector store (cached for performance)."""
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectordb = Chroma(
        collection_name="hr-rag",
        embedding_function=embeddings,
        persist_directory=PERSIST_DIR,
    )
    return vectordb.as_retriever(search_kwargs={"k": 4})


@st.cache_resource
def load_llm():
    """Load the LLM (cached for performance)."""
    return ChatOpenAI(model="gpt-4o-mini", temperature=0.3)


def format_docs(docs):
    """Format documents with metadata for better context."""
    formatted = []
    for d in docs:
        source_info = f"[Source: {d.metadata.get('document_name', 'Unknown')}, Page {d.metadata.get('page', 'N/A')}]"
        formatted.append(f"{source_info}\n{d.page_content}")
    return "\n\n---\n\n".join(formatted)


def get_sources(docs):
    """Extract unique sources from documents."""
    seen = set()
    sources = []
    for d in docs:
        source = f"{d.metadata.get('document_name', 'Unknown')} - Page {d.metadata.get('page', 'N/A')}"
        if source not in seen:
            sources.append(source)
            seen.add(source)
    return sources


def generate_response(question, chat_history):
    """Generate response using RAG."""
    retriever = load_vectorstore()
    llm = load_llm()
    
    # Retrieve relevant documents
    docs = retriever.invoke(question)
    context = format_docs(docs)
    
    # Build prompt
    prompt = ChatPromptTemplate.from_messages([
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
    ])
    
    # Generate response
    chain = prompt | llm | StrOutputParser()
    response = chain.invoke({
        "context": context,
        "question": question,
        "chat_history": chat_history
    })
    
    return response, get_sources(docs)


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Header
st.title("🤖 HR Support Chatbot")
st.markdown("**Powered by RAG (Retrieval-Augmented Generation)**")
st.markdown("---")

# Sidebar with info
with st.sidebar:
    st.header("ℹ️ About")
    st.write("""
    This chatbot uses AI to answer your HR-related questions based on the 
    HR Support Desk Knowledge Base.
    
    **Features:**
    - 💬 Conversational AI
    - 📚 Source citations
    - 🔍 Context-aware responses
    """)
    
    st.markdown("---")
    
    if st.button("🗑️ Clear Chat History [NOT IMPLEMENTED]"):
        st.session_state.messages = []
        st.session_state.chat_history = []
        st.rerun()
    
    st.markdown("---")
    st.caption("Built with LangChain & Streamlit")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "sources" in message:
            with st.expander("📚 Sources"):
                for source in message["sources"]:
                    st.markdown(f"• {source}")

# Chat input
if prompt := st.chat_input("Ask me anything about HR policies..."):
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response, sources = generate_response(prompt, st.session_state.chat_history)
                st.markdown(response)
                
                # Show sources
                with st.expander("📚 Sources"):
                    for source in sources:
                        st.markdown(f"• {source}")
                
                # Update session state
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response,
                    "sources": sources
                })
                
                # Update chat history (keep last 6 messages)
                st.session_state.chat_history.append(HumanMessage(content=prompt))
                st.session_state.chat_history.append(AIMessage(content=response))
                if len(st.session_state.chat_history) > 6:
                    st.session_state.chat_history = st.session_state.chat_history[-6:]
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.error("Please make sure the vector database is initialized. Run ingestion.py first.")

# Welcome message if no messages
if len(st.session_state.messages) == 0:
    st.info("👋 Welcome! Ask me anything about HR policies, procedures, and guidelines.")
