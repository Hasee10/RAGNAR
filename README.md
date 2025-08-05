# 🧠 Local RAG Pipeline for Educational Code Generation

A complete **local Retrieval-Augmented Generation (RAG) pipeline** built in Python, designed with modularity and education in mind. This system helps you understand how LLMs work under the hood while building practical applications.

## 🎯 What You'll Learn

| Skill | What You'll Understand |
|------|--------------------------|
| **RAG** | How retrieval improves LLM performance |
| **LLMs** | How to structure prompts for better code output |
| **Embeddings** | How vector search works in ChromaDB |
| **Modularity** | How to break a project into clean components |
| **Prompt Engineering** | How to control LLM behavior using structured instructions |
| **Local Deployment** | How to run LLMs without using the internet |
| **CLI Development** | How to interact with models via the terminal |
| **Agentic Thinking** | How RAG can be extended into memory/tool-using agents |

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Input    │───▶│   RAG Pipeline  │───▶│  Generated Code │
│   (CLI/Query)   │    │                 │    │   + Learning    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Vector DB      │◀───│   Retriever     │◀───│  Code Snippets  │
│  (ChromaDB)     │    │   (Embeddings)  │    │   (data/)       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Local LLM      │◀───│  Prompt Manager │◀───│  Prompt Templates│
│  (Ollama/LM)    │    │   (RAG Context) │    │   (prompts.py)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📁 Project Structure

```
project_root/
│
├── llm_interface.py         # Interface to local LLM: prepares prompt, handles output
├── retriever.py             # Handles ChromaDB-based document indexing & search
├── prompts.py               # Stores reusable prompt templates (overview, breakdown, code-gen)
├── app.py                   # The main CLI or driver script that links it all
├── utils.py                 # Helper functions for saving results, formatting text, etc.
├── data/
│   └── code_snippets/       # Directory for .txt/.md modular code snippets for RAG
├── README.md                # Learning-focused explanation of the system
└── requirements.txt         # Dependencies list
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Local LLM

Choose one of these options:

#### Option A: Ollama (Recommended)
```bash
# Install Ollama from https://ollama.ai
ollama pull deepseek-coder:6.7b
# or
ollama pull mistral:7b
# or
ollama pull codellama:7b
```

#### Option B: LM Studio
1. Download LM Studio from https://lmstudio.ai
2. Download a model (DeepSeek, Mistral, CodeLLaMA)
3. Start the local server

### 3. Run the System

```bash
# Test the system
python app.py --test

# Interactive mode (recommended for learning)
python app.py --interactive

# Generate a project
python app.py "Build me a Python calculator"

# Ask a question
python app.py "How do I use Python decorators?" --save
```

## 🧠 Understanding RAG (Retrieval-Augmented Generation)

### What is RAG?

RAG is a technique that combines **information retrieval** with **text generation** to create more accurate and contextual responses. Here's how it works:

1. **Retrieval**: When you ask a question, the system searches through a knowledge base to find relevant information
2. **Augmentation**: The retrieved information is added to your question as context
3. **Generation**: The LLM generates a response using both your question and the retrieved context

### Why RAG Matters

Traditional LLMs have limitations:
- **Limited Knowledge**: They only know what they were trained on
- **No Recent Information**: Can't access new or updated information
- **Hallucinations**: May make up facts when uncertain

RAG solves these by:
- **Dynamic Knowledge**: Can access any document or codebase
- **Up-to-date Information**: Always uses the latest available data
- **Factual Responses**: Grounds responses in retrieved documents

### How Our RAG Pipeline Works

```
1. User Query: "Build me a Python calculator"
   │
2. Embedding Generation: Convert query to vector
   │
3. Vector Search: Find similar code snippets in database
   │
4. Context Assembly: Combine query + retrieved snippets
   │
5. LLM Generation: Generate response with context
   │
6. Educational Output: Code + explanations + learning points
```

## 🔧 System Components Explained

### 1. `retriever.py` - The Knowledge Base

**What it does:**
- Manages a vector database (ChromaDB) of code snippets
- Converts text to embeddings using sentence transformers
- Performs similarity search to find relevant documents

**Key Concepts:**
- **Embeddings**: Numerical representations of text that capture meaning
- **Vector Search**: Finding similar documents by comparing embeddings
- **ChromaDB**: A vector database that stores and searches embeddings efficiently

**Why it's important:**
- Provides the "retrieval" part of RAG
- Enables the system to find relevant code examples
- Makes responses more accurate and contextual

### 2. `llm_interface.py` - The Brain Interface

**What it does:**
- Connects to local LLMs (Ollama, LM Studio)
- Formats prompts for different LLM APIs
- Handles response parsing and error handling

**Key Concepts:**
- **API Abstraction**: Works with different LLM providers
- **Prompt Engineering**: Structures inputs for optimal LLM performance
- **Response Processing**: Extracts and validates LLM outputs

**Why it's important:**
- Provides the "generation" part of RAG
- Handles the complexity of different LLM APIs
- Ensures reliable communication with the language model

### 3. `prompts.py` - The Instruction Manual

**What it does:**
- Contains templates for different types of prompts
- Structures educational responses
- Ensures consistent, high-quality output

**Key Concepts:**
- **Prompt Templates**: Reusable patterns for different tasks
- **Educational Formatting**: Structures responses for learning
- **Context Integration**: Combines user input with retrieved documents

**Why it's important:**
- Controls how the LLM behaves and responds
- Ensures educational value in all outputs
- Makes the system more predictable and useful

### 4. `app.py` - The Orchestrator

**What it does:**
- Coordinates all components
- Provides user interface (CLI)
- Manages the complete RAG workflow

**Key Concepts:**
- **Pipeline Orchestration**: Coordinates multiple components
- **User Experience**: Provides intuitive interface
- **Error Handling**: Manages failures gracefully

**Why it's important:**
- Brings everything together into a usable system
- Provides the user interface for interaction
- Handles the complexity of the RAG pipeline

## 🎓 Learning Path

### Phase 1: Understanding the Basics
1. **Read the code**: Start with `app.py` to see the high-level flow
2. **Run examples**: Try the interactive mode to see RAG in action
3. **Study prompts**: Look at `prompts.py` to understand prompt engineering

### Phase 2: Deep Dive into Components
1. **Vector Search**: Study `retriever.py` to understand embeddings and similarity
2. **LLM Integration**: Examine `llm_interface.py` to see how LLMs work
3. **System Design**: Understand how components interact in `app.py`

### Phase 3: Experimentation and Extension
1. **Add new prompts**: Create custom prompt templates in `prompts.py`
2. **Try different models**: Test with different LLMs (Mistral, CodeLLaMA)
3. **Extend functionality**: Add new features like memory or tool usage

## 🔄 How to Swap Models

### Using Different LLMs

The system supports multiple local LLMs. Here's how to switch:

#### DeepSeek Coder (Recommended for Code)
```bash
# With Ollama
ollama pull deepseek-coder:6.7b

# Update config.yaml
llm:
  model_name: "deepseek-coder:6.7b"
```

#### Mistral 7B (Good All-Around)
```bash
# With Ollama
ollama pull mistral:7b

# Update config.yaml
llm:
  model_name: "mistral:7b"
```

#### Code LLaMA (Specialized for Code)
```bash
# With Ollama
ollama pull codellama:7b

# Update config.yaml
llm:
  model_name: "codellama:7b"
```

### Using LM Studio

1. Download your preferred model in LM Studio
2. Start the local server (usually on port 1234)
3. Update the configuration:

```yaml
llm:
  api_type: "lmstudio"
  base_url: "http://localhost:1234"
  model_name: "your-model-name"
```

## 🧪 Things to Try Yourself

### 1. Experiment with Prompts
- Modify prompts in `prompts.py` to see how they affect output
- Try different prompt styles (detailed vs. concise)
- Experiment with system messages

### 2. Test Different Retrieval Strategies
- Change the number of retrieved documents (`top_k`)
- Adjust similarity thresholds
- Try different embedding models

### 3. Add Your Own Code Snippets
- Add your own code examples to `data/code_snippets/`
- Test how the system uses your examples
- Organize snippets by topic or difficulty

### 4. Extend the System
- Add support for more LLM providers
- Implement conversation memory
- Add code execution capabilities
- Create a web interface

### 5. Analyze Performance
- Compare different models on the same task
- Measure response quality and speed
- Test with different types of queries

## 🔍 Understanding the Output

### Project Generation Output

When you request a project, you get:

1. **Project Overview**: High-level understanding of what to build
2. **Task Breakdown**: Modular components and their relationships
3. **Component Code**: Detailed implementation for each component
4. **Educational Explanations**: Why each design decision was made
5. **Learning Points**: Key concepts demonstrated in the code

### Question Answering Output

When you ask a question, you get:

1. **Direct Answer**: Comprehensive response to your question
2. **Code Examples**: Relevant code snippets from the database
3. **Explanations**: Why the answer is structured this way
4. **Learning Context**: How this fits into broader programming concepts

## 🛠️ Troubleshooting

### Common Issues

**LLM Connection Failed**
- Ensure your local LLM is running
- Check the API URL and port
- Verify the model name is correct

**No Documents Retrieved**
- Check that code snippets exist in `data/code_snippets/`
- Verify the vector database was created properly
- Try running with `--test` to check components

**Poor Quality Responses**
- Try a different LLM model
- Adjust the number of retrieved documents
- Modify prompts in `prompts.py`

### Getting Help

1. **Check the logs**: Look for error messages in the console
2. **Test components**: Use `python app.py --test`
3. **Verify setup**: Ensure all dependencies are installed
4. **Check configuration**: Review `config.yaml` settings

## 🚀 Next Steps: Building an Agentic System

This RAG pipeline is the foundation for more advanced AI systems. Here's how you can extend it:

### 1. Add Memory
- Store conversation history
- Remember user preferences
- Build context over multiple interactions

### 2. Add Tool Usage
- Execute generated code
- Search the web for information
- Interact with APIs and databases

### 3. Add Planning
- Break complex tasks into steps
- Generate execution plans
- Monitor progress and adjust

### 4. Add Learning
- Improve responses based on feedback
- Adapt to user preferences
- Learn from successful patterns

## 📚 Additional Resources

### RAG and LLMs
- [RAG Paper](https://arxiv.org/abs/2005.11401) - Original RAG research
- [ChromaDB Documentation](https://docs.trychroma.com/) - Vector database guide
- [Sentence Transformers](https://www.sbert.net/) - Embedding models

### Local LLMs
- [Ollama](https://ollama.ai/) - Easy local LLM deployment
- [LM Studio](https://lmstudio.ai/) - GUI for local LLMs
- [LocalAI](https://localai.io/) - Self-hosted AI platform

### Prompt Engineering
- [OpenAI Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering)
- [Anthropic Prompt Engineering](https://docs.anthropic.com/claude/docs/prompt-engineering)

## 🤝 Contributing

This project is designed for learning. Feel free to:

- **Fork and experiment**: Try your own modifications
- **Share improvements**: Submit pull requests with enhancements
- **Ask questions**: Open issues for clarification
- **Document discoveries**: Add to the README with your findings

## 📄 License

This project is open source and available under the MIT License. Use it for learning, experimentation, and building your own AI systems!

---

**Happy Learning! 🎓**

Remember: The goal is not just to use this system, but to understand how it works and extend it with your own ideas. Every line of code is an opportunity to learn something new about AI, programming, and system design. 