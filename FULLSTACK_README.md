# 🚀 RAG Pipeline Full-Stack Application

A complete **full-stack application** that combines a beautiful React frontend with our powerful local RAG pipeline backend. This gives you a modern web interface to interact with the AI code generation system.

## 🏗️ Architecture

```
┌─────────────────┐    HTTP/JSON    ┌─────────────────┐
│   React Frontend│◄──────────────►│  FastAPI Backend│
│   (Port 3000)   │                │   (Port 8000)   │
└─────────────────┘                └─────────────────┘
                                           │
                                           ▼
                                   ┌─────────────────┐
                                   │   RAG Pipeline  │
                                   │  (Local LLM)    │
                                   └─────────────────┘
```

## 🎯 Features

### Frontend (React + TypeScript)
- **Beautiful 3D Background**: Animated background with Three.js
- **Real-time Chat Interface**: Interactive chat with the AI
- **Project Generation**: Generate complete projects from descriptions
- **Dark/Light Theme**: Toggle between themes
- **Responsive Design**: Works on desktop and mobile
- **Real-time Status**: See AI agent status and processing

### Backend (FastAPI + Python)
- **RESTful API**: Clean API endpoints for all functionality
- **RAG Integration**: Full integration with our RAG pipeline
- **CORS Support**: Cross-origin requests for frontend
- **Error Handling**: Comprehensive error handling and responses
- **API Documentation**: Auto-generated docs at `/docs`

## 🚀 Quick Start

### Option 1: One-Command Startup (Recommended)

```bash
# Install all dependencies and start both servers
python start_app.py
```

This will:
1. Install Python dependencies
2. Install Node.js dependencies
3. Test the RAG pipeline
4. Start the backend API server
5. Start the frontend development server

### Option 2: Manual Setup

#### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### Step 2: Install Node.js Dependencies
```bash
npm install
```

#### Step 3: Test the System
```bash
python test_system.py
```

#### Step 4: Start the Backend
```bash
python api_server.py
```

#### Step 5: Start the Frontend (in a new terminal)
```bash
npm run dev
```

## 🌐 Access Points

Once running, you can access:

- **Frontend Application**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📡 API Endpoints

### Chat Endpoints
- `POST /chat` - Send a message and get AI response
- `POST /generate-project` - Generate a complete project

### System Endpoints
- `GET /health` - System health check
- `GET /status` - System status and component info
- `POST /test-llm` - Test LLM connection
- `POST /reset-database` - Reset vector database

### Example API Usage

```bash
# Chat with the AI
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I use Python decorators?"}'

# Generate a project
curl -X POST "http://localhost:8000/generate-project" \
  -H "Content-Type: application/json" \
  -d '{"description": "Build me a Python calculator"}'

# Check system status
curl "http://localhost:8000/status"
```

## 🎨 Frontend Features

### Chat Interface
- **Real-time Messaging**: Send messages and get instant responses
- **Project Detection**: Automatically detects project requests (build/create/make)
- **Code Highlighting**: Beautiful syntax highlighting for generated code
- **Message History**: View conversation history
- **Clear Chat**: Reset conversation with one click

### Visual Design
- **3D Background**: Animated Three.js background
- **Smooth Animations**: Framer Motion animations throughout
- **Theme Toggle**: Switch between dark and light modes
- **Responsive Layout**: Works on all screen sizes
- **Loading States**: Beautiful loading animations

### Agent Status
- **Real-time Status**: See what the AI is doing
- **Processing Indicators**: Visual feedback during generation
- **Error Handling**: Clear error messages and recovery

## 🔧 Configuration

### Backend Configuration
Edit `config.yaml` to customize:
- LLM model and API settings
- Vector database configuration
- Retrieval parameters

### Frontend Configuration
- API endpoint: Edit `components/ChatInterface.tsx` to change the backend URL
- Styling: Modify `styles/globals.css` for custom styling
- Components: Customize individual components in the `components/` directory

## 🛠️ Development

### Backend Development
```bash
# Start backend with auto-reload
python api_server.py

# Test API endpoints
curl http://localhost:8000/health
```

### Frontend Development
```bash
# Start frontend with hot reload
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Adding New Features

#### Backend
1. Add new endpoints in `api_server.py`
2. Create Pydantic models for request/response
3. Integrate with RAG pipeline components

#### Frontend
1. Create new components in `components/`
2. Add API calls in `ChatInterface.tsx`
3. Update styling in `styles/globals.css`

## 🐛 Troubleshooting

### Common Issues

**Frontend can't connect to backend:**
- Ensure backend is running on port 8000
- Check CORS settings in `api_server.py`
- Verify API endpoint URL in frontend

**LLM connection fails:**
- Make sure Ollama/LM Studio is running
- Check model name in configuration
- Test with `curl http://localhost:8000/test-llm`

**Dependencies missing:**
```bash
# Reinstall Python dependencies
pip install -r requirements.txt

# Reinstall Node.js dependencies
rm -rf node_modules package-lock.json
npm install
```

**Port conflicts:**
- Backend: Change port in `api_server.py`
- Frontend: Change port in `vite.config.ts`

### Debug Mode

```bash
# Backend with debug logging
python api_server.py --log-level debug

# Frontend with debug info
npm run dev -- --debug
```

## 📁 Project Structure

```
RAGNAR/
├── Frontend Files
│   ├── App.tsx                 # Main React component
│   ├── main.tsx                # React entry point
│   ├── index.html              # HTML template
│   ├── package.json            # Node.js dependencies
│   ├── vite.config.ts          # Vite configuration
│   ├── tsconfig.json           # TypeScript config
│   ├── components/             # React components
│   │   ├── ChatInterface.tsx   # Main chat interface
│   │   ├── ChatInput.tsx       # Message input
│   │   ├── ChatMessage.tsx     # Message display
│   │   ├── AgentStatus.tsx     # Status indicator
│   │   ├── Background3D.tsx    # 3D background
│   │   └── ui/                 # UI components
│   └── styles/
│       └── globals.css         # Global styles
│
├── Backend Files
│   ├── api_server.py           # FastAPI server
│   ├── app.py                  # CLI application
│   ├── retriever.py            # Vector database
│   ├── llm_interface.py        # LLM integration
│   ├── prompts.py              # Prompt templates
│   ├── utils.py                # Helper functions
│   └── requirements.txt        # Python dependencies
│
├── Data & Output
│   ├── data/code_snippets/     # Sample code examples
│   ├── outputs/                # Generated responses
│   └── chroma_db/              # Vector database
│
└── Scripts
    ├── start_app.py            # Full-stack startup script
    ├── test_system.py          # System testing
    └── demo.py                 # RAG demonstration
```

## 🚀 Deployment

### Production Build

```bash
# Build frontend
npm run build

# Start production backend
python api_server.py
```

### Docker Deployment

```dockerfile
# Dockerfile example
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN npm install && npm run build

EXPOSE 8000
CMD ["python", "api_server.py"]
```

## 🎓 Learning Resources

- **FastAPI**: https://fastapi.tiangolo.com/
- **React**: https://react.dev/
- **TypeScript**: https://www.typescriptlang.org/
- **Vite**: https://vitejs.dev/
- **Tailwind CSS**: https://tailwindcss.com/

## 🤝 Contributing

1. **Fork the repository**
2. **Create a feature branch**
3. **Make your changes**
4. **Test thoroughly**
5. **Submit a pull request**

## 📄 License

This project is open source and available under the MIT License.

---

## 🎉 Congratulations!

You now have a **complete full-stack AI application** that combines:
- **Beautiful React frontend** with modern UI/UX
- **Powerful FastAPI backend** with comprehensive API
- **Local RAG pipeline** for intelligent code generation
- **Educational focus** for learning and experimentation

**Happy Building! 🚀** 