# Streamlit Chatbot Setup Guide

## 📋 Prerequisites

- Python 3.13 (or 3.10+)
- Virtual environment activated
- Vector database initialized (run `ingestion.py` first)

## 🚀 Installation

### 1. Install Streamlit

```bash
pip install streamlit
```

### 2. Verify Installation

```bash
streamlit --version
```

You should see something like: `Streamlit, version 1.x.x`

## 🎯 Running the Streamlit Chatbot

### Basic Command

```bash
streamlit run streamlit_version.py
```

### With Custom Port

```bash
streamlit run streamlit_version.py --server.port 8080
```

### With Auto-reload Disabled

```bash
streamlit run streamlit_version.py --server.runOnSave false
```

## 🌐 Accessing the Application

Once running, the app will automatically open in your browser at:
- **Local URL**: http://localhost:8501
- **Network URL**: http://192.168.x.x:8501 (for access from other devices on your network)

## 🎨 Features

### Chat Interface
- **Real-time messaging**: Type your question and get instant AI responses
- **Source citations**: Each answer shows which documents/pages were used
- **Chat history**: Maintains conversation context
- **Clear button**: Reset the conversation anytime

### Sidebar
- Information about the chatbot
- Clear chat history button
- Credits and version info

## 🛠️ Configuration Options

### Customize Theme

Create a `.streamlit/config.toml` file in your project:

```toml
[theme]
primaryColor = "#FF4B4B"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"

[server]
port = 8501
headless = false
```

### Environment Variables

Make sure your `.env` file contains:

```bash
OPENAI_API_KEY=your-api-key-here
```

## 📝 Common Issues & Solutions

### Issue 1: "Vector database not found"

**Solution**: Run the ingestion script first
```bash
python3 ingestion.py
```

### Issue 2: "Port already in use"

**Solution**: Use a different port
```bash
streamlit run streamlit_version.py --server.port 8502
```

### Issue 3: "Module not found: streamlit"

**Solution**: Make sure you're in the correct virtual environment
```bash
source .venv/bin/activate  # macOS/Linux
pip install streamlit
```

### Issue 4: OpenAI API Key Error

**Solution**: Verify your `.env` file exists and contains the API key
```bash
cat .env  # Should show OPENAI_API_KEY=sk-...
```

## 🔧 Advanced Usage

### Run on Specific Network Interface

```bash
streamlit run streamlit_version.py --server.address 0.0.0.0
```

### Run in Production Mode

```bash
streamlit run streamlit_version.py --server.headless true
```

### Enable File Watching

```bash
streamlit run streamlit_version.py --server.fileWatcherType auto
```

## 📊 Performance Tips

1. **Caching**: The app uses `@st.cache_resource` for vector store and LLM loading
2. **Session State**: Chat history is maintained in session state
3. **Lazy Loading**: Resources are only loaded when needed

## 🚢 Deployment

### Deploy to Streamlit Cloud

1. Push your code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repository
4. Add secrets (OPENAI_API_KEY) in the Streamlit Cloud dashboard
5. Deploy!

### Local Network Sharing

```bash
streamlit run streamlit_version.py --server.address 0.0.0.0 --server.port 8501
```

Then share your network URL with others on the same network.

## 📚 Additional Resources

- [Streamlit Documentation](https://docs.streamlit.io)
- [Streamlit Gallery](https://streamlit.io/gallery)
- [LangChain + Streamlit Examples](https://python.langchain.com/docs/integrations/tools/streamlit)

## 🐛 Debugging

Enable debug mode:

```bash
streamlit run streamlit_version.py --logger.level=debug
```

View logs:
```bash
streamlit run streamlit_version.py --logger.level=info
```

## 💡 Tips

- Use `Ctrl+C` in terminal to stop the server
- The browser will auto-reload when you save changes to the code
- Use the hamburger menu (☰) in the top-right to access settings
- Press `R` in the browser to manually reload the app
- Press `C` to clear cache

---

**Happy Chatting! 🎉**
