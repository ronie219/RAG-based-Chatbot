# Quick Setup Guide

## Step-by-Step Installation

### 1. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** This may take several minutes as it downloads:
- Django and DRF
- Langchain and dependencies
- Transformers and PyTorch (large download)
- FAISS for vector search
- Streamlit

### 3. Set Up Django Database

```bash
python manage.py migrate
```

### 4. (Optional) Create Admin User

```bash
python manage.py createsuperuser
```

### 5. Verify Knowledge Base

Check that you have documents in the `knowledge_base/` directory:
- `sample_document_1.txt` - About AI and ML
- `sample_document_2.txt` - About RAG
- `sample_document_3.txt` - About Django

You can add more `.txt` files here.

### 6. Start the Backend

**Windows:**
```bash
start_backend.bat
```
or
```bash
python manage.py runserver
```

**Linux/Mac:**
```bash
./start_backend.sh
```
or
```bash
python manage.py runserver
```

The backend will start at `http://localhost:8000`

**First Run Note:** The first time you start the backend, it will:
- Download the embedding model (sentence-transformers/all-MiniLM-L6-v2)
- Download the LLM model (gpt2 by default)
- Create the vector store from your knowledge base

This may take 5-10 minutes depending on your internet connection.

### 7. Start the Frontend (in a new terminal)

**Windows:**
```bash
start_frontend.bat
```
or
```bash
streamlit run streamlit_app.py
```

**Linux/Mac:**
```bash
./start_frontend.sh
```
or
```bash
streamlit run streamlit_app.py
```

The frontend will open at `http://localhost:8501`

## Testing the Setup

1. Open the Streamlit app in your browser
2. Type a question like: "What is RAG?"
3. Click "Send"
4. Wait for the response (first request may take longer)
5. Check the "Sources" section to see retrieved documents

## Troubleshooting

### Issue: Import errors for langchain

If you get import errors, try:
```bash
pip install langchain-community
```

### Issue: Model download fails

The models are downloaded from HuggingFace. If downloads fail:
1. Check your internet connection
2. Try again later (HuggingFace may be temporarily unavailable)
3. For GPT-2, you can manually download from: https://huggingface.co/gpt2

### Issue: Out of memory

If you get memory errors:
1. Use a smaller model: Set environment variable `LLM_MODEL_NAME=gpt2`
2. Close other applications
3. Reduce the number of retrieved documents (edit `k` parameter in `rag_service.py`)

### Issue: Vector store creation fails

If vector store creation fails:
1. Ensure you have `.txt` files in `knowledge_base/` directory
2. Check file permissions
3. Delete the `vector_store/` directory and try again

## Customization

### Change the LLM Model

Set environment variable before starting:
```bash
# Windows
set LLM_MODEL_NAME=EleutherAI/gpt-neo-1.3B
python manage.py runserver

# Linux/Mac
export LLM_MODEL_NAME=EleutherAI/gpt-neo-1.3B
python manage.py runserver
```

Available models:
- `gpt2` (default, fastest, ~500MB)
- `EleutherAI/gpt-neo-1.3B` (better quality, ~5GB)
- `EleutherAI/gpt-j-6B` (best quality, ~24GB, requires GPU)

### Change API URL

Edit `streamlit_app.py`:
```python
API_BASE_URL = os.environ.get('API_BASE_URL', 'http://localhost:8000')
```

Or set environment variable:
```bash
export API_BASE_URL=http://your-server:8000
```

## Next Steps

- Add more documents to `knowledge_base/`
- Customize the prompt in `llm_service.py`
- Adjust retrieval parameters in `rag_service.py`
- Modify the UI in `streamlit_app.py`

## Production Deployment

For production:
1. Set `DEBUG=False` in `rag_chatbot/settings.py`
2. Set a secure `SECRET_KEY`
3. Use a production WSGI server (gunicorn, uwsgi)
4. Set up proper database (PostgreSQL recommended)
5. Configure CORS if needed
6. Use environment variables for sensitive settings

