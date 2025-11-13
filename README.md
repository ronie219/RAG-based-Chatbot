# RAG-Based Chatbot with Langchain, Django, and Streamlit

A comprehensive Retrieval-Augmented Generation (RAG) chatbot system that combines Django REST Framework backend, Langchain for document retrieval, open-source LLMs for generation, and Streamlit for the frontend interface.

## Features

- **RAG Architecture**: Retrieves relevant information from a knowledge base before generating responses
- **Django REST API**: Robust backend API using Django and Django REST Framework
- **Langchain Integration**: Uses Langchain for document processing and FAISS for vector storage
- **Open-Source LLM**: Supports GPT-Neo, GPT-J, GPT-2, and other HuggingFace models
- **Streamlit Frontend**: Beautiful and interactive chat interface
- **Source Citations**: Shows sources used to generate each response
- **Error Handling**: Comprehensive error handling and logging

## Architecture

```
┌─────────────┐
│  Streamlit  │
│   Frontend  │
└──────┬──────┘
       │ HTTP POST
       ▼
┌─────────────────┐
│  Django REST    │
│     API         │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│   RAG Service   │
└──────┬──────────┘
       │
       ├──────────────┐
       ▼              ▼
┌─────────────┐  ┌─────────────┐
│   Vector    │  │     LLM     │
│   Store     │  │   Service   │
│  (FAISS)    │  │ (Transformers)
└─────────────┘  └─────────────┘
```

## Prerequisites

### Option 1: Local Development
- Python 3.9 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Option 2: Docker (Recommended)
- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)
- At least 4GB of available RAM
- 10GB of free disk space

## Quick Start with Docker

1. **Create environment file:**
   ```bash
   cp .env.example .env
   ```

2. **Start services:**
   ```bash
   docker-compose up --build
   ```

3. **Access the application:**
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000

For detailed Docker instructions, see [DOCKER.md](DOCKER.md).

## Installation (Local Development)

1. **Clone or navigate to the project directory**

2. **Create and activate a virtual environment** (if not already created):
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up the Django project**:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser  # Optional, for admin access
   ```

5. **Prepare the knowledge base**:
   - Add your documents (`.txt` files) to the `knowledge_base/` directory
   - Sample documents are already included
   - The vector store will be automatically created on first run

## Docker Deployment

The project includes complete Docker support with separate containers for backend and frontend.

### Quick Docker Start

```bash
# Copy environment file
cp .env.example .env

# Start all services
docker-compose up --build

# Or for production
docker-compose -f docker-compose.prod.yml up -d
```

See [DOCKER.md](DOCKER.md) for comprehensive Docker documentation.

## Configuration

### Environment Variables

All configuration is managed through the `.env` file. Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

### Environment Variables (Optional)

You can set these environment variables to customize the behavior:

- `SECRET_KEY`: Django secret key (default: auto-generated)
- `DEBUG`: Set to `False` for production (default: `True`)
- `LLM_MODEL_NAME`: HuggingFace model name (default: `gpt2`)
  - Options: `gpt2`, `EleutherAI/gpt-neo-1.3B`, `EleutherAI/gpt-j-6B`, etc.
- `API_BASE_URL`: Base URL for the Django API (default: `http://localhost:8000`)

### Model Selection

For better performance, you can use larger models:
- **GPT-2** (default): Fast, lightweight, good for testing
- **GPT-Neo 1.3B**: Better quality, requires more memory
- **GPT-J 6B**: High quality, requires significant memory and GPU

Note: Larger models require more RAM/VRAM and take longer to load.

## Usage

### 1. Start the Django Backend

In one terminal:
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

### 2. Start the Streamlit Frontend

In another terminal:
```bash
streamlit run streamlit_app.py
```

The frontend will open in your browser at `http://localhost:8501`

### 3. Interact with the Chatbot

- Type your questions in the input field
- Click "Send" or press Enter
- View the bot's response with source citations
- Click on "Sources" to see the retrieved documents

## API Endpoints

### POST `/api/chat/`

Send a chat message and receive a response.

**Request Body:**
```json
{
    "message": "What is RAG?",
    "conversation_id": "optional-conversation-id"
}
```

**Response:**
```json
{
    "response": "RAG stands for Retrieval-Augmented Generation...",
    "conversation_id": "conversation-id",
    "sources": [
        {
            "content": "Retrieval-Augmented Generation, or RAG...",
            "score": 0.85,
            "metadata": {}
        }
    ]
}
```

## Project Structure

```
.
├── rag_chatbot/          # Django project settings
│   ├── settings.py       # Django configuration
│   ├── urls.py          # Main URL routing
│   └── wsgi.py          # WSGI configuration
├── chatbot/              # Django app
│   ├── services/        # Business logic services
│   │   ├── vector_store.py    # FAISS vector store service
│   │   ├── llm_service.py      # LLM generation service
│   │   ├── rag_service.py      # RAG orchestration
│   │   └── service_factory.py  # Service factory (singleton)
│   ├── views.py         # API views
│   ├── serializers.py   # DRF serializers
│   └── urls.py          # App URL routing
├── knowledge_base/       # Document storage
│   └── *.txt            # Knowledge base documents
├── vector_store/         # Generated vector store (auto-created)
├── streamlit_app.py     # Streamlit frontend
├── manage.py            # Django management script
├── requirements.txt     # Python dependencies
├── Dockerfile.backend   # Backend Docker image
├── Dockerfile.frontend  # Frontend Docker image
├── docker-compose.yml   # Docker Compose configuration
├── .env.example         # Environment variables template
├── .env                 # Environment variables (create from .env.example)
├── DOCKER.md           # Docker documentation
└── README.md           # This file
```

## Design Patterns Used

1. **Factory Pattern**: `ServiceFactory` manages service instance creation
2. **Singleton Pattern**: Services are created once and reused
3. **Service Layer Pattern**: Business logic separated from views
4. **Repository Pattern**: Vector store abstracts data access

## Adding Documents to Knowledge Base

1. Add `.txt` files to the `knowledge_base/` directory
2. The system will automatically:
   - Load documents on first run
   - Create embeddings
   - Build the FAISS vector store
3. To rebuild the vector store, delete the `vector_store/` directory

## Troubleshooting

### Issue: "Could not connect to API"
- Ensure Django server is running on port 8000
- Check that `API_BASE_URL` in `streamlit_app.py` matches your Django server URL

### Issue: "Model loading takes too long"
- Use a smaller model like `gpt2` for faster loading
- Ensure you have sufficient RAM/VRAM for larger models
- Consider using GPU acceleration for better performance

### Issue: "No documents found"
- Ensure `.txt` files exist in the `knowledge_base/` directory
- Check file permissions
- Review logs in `chatbot.log`

### Issue: "Memory errors"
- Use a smaller LLM model
- Reduce the number of retrieved documents (change `k` parameter)
- Close other applications to free up memory

## Logging

Logs are written to:
- Console output
- `chatbot.log` file

Log levels can be configured in `rag_chatbot/settings.py`

## Testing

Test the API directly using curl:

```bash
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "What is artificial intelligence?"}'
```

## Performance Considerations

- **First Request**: May take longer as models are loaded
- **Subsequent Requests**: Faster due to model caching
- **Vector Store**: FAISS provides fast similarity search
- **Model Size**: Larger models provide better quality but slower inference

## Future Enhancements

- Support for multiple knowledge bases
- Conversation history persistence
- User authentication
- Model fine-tuning capabilities
- Support for additional vector databases (Pinecone, Weaviate)
- WebSocket support for real-time streaming responses

## License

This project is open source and available for educational and commercial use.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Support

For issues or questions, please check the logs in `chatbot.log` or open an issue in the project repository.

