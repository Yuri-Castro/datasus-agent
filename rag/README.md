# DATASUS RAG System

A Retrieval Augmented Generation (RAG) system for querying DATASUS (Brazilian Public Health Data) using LangChain, ChromaDB, and LLMs.

## Features

- 🤖 **LangChain Agent**: Intelligent agent with multiple tools for DATASUS queries
- 📚 **RAG with ChromaDB**: Vector store for efficient document retrieval
- 🔍 **Multiple Tools**: 
  - Knowledge base search
  - DATASUS statistics retrieval
  - Mortality rate calculations
  - CID-10 code search
  - Brazilian state information
  - SQL query examples
- 🌐 **FastAPI Backend**: REST API compatible with Next.js frontend
- 🎯 **DATASUS Systems Supported**: SIM, SIH, CNES, SINAN, SIA

## Architecture

```
┌─────────────┐
│  Next.js    │
│  Frontend   │
└──────┬──────┘
       │ HTTP
       ↓
┌─────────────┐      ┌──────────────┐
│   FastAPI   │ ←──→ │  LangChain   │
│   Server    │      │    Agent     │
└─────────────┘      └──────┬───────┘
                            │
                     ┌──────┴───────┐
                     ↓              ↓
              ┌────────────┐  ┌─────────┐
              │  ChromaDB  │  │  Tools  │
              │  (Vector   │  │  (CID10,│
              │   Store)   │  │  Stats) │
              └────────────┘  └─────────┘
```

## Installation

### Prerequisites

- Python 3.9+
- Node.js 18+ (for Next.js frontend)
- Anthropic API key or OpenAI API key

### Setup

1. **Clone and navigate to the project:**
```bash
cd /home/mrcastro/personal/datasus-project/rag
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate  # On Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

Required in `.env`:
```env
ANTHROPIC_API_KEY=your_key_here
# or
OPENAI_API_KEY=your_key_here
```

## Usage

### Starting the Backend

```bash
python main.py
```

The API will be available at `http://localhost:8000`

### API Endpoints

- `GET /` - API information
- `GET /health` - Health check and knowledge base status
- `POST /api/chat` - Query the DATASUS agent
- `POST /api/ingest` - Add documents to knowledge base

### Example Query

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Quantos homicídios aconteceram em São Paulo em 2023?"
  }'
```

### Integration with Next.js Frontend

Update your Next.js API route to proxy to the Python backend:

```typescript
// app/api/chat/route.ts
export async function POST(req: Request) {
  const payload = await req.json();
  
  const response = await fetch('http://localhost:8000/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  
  return Response.json(await response.json());
}
```

## Project Structure

```
rag/
├── main.py              # FastAPI server
├── agent.py             # LangChain agent implementation
├── config.py            # Configuration settings
├── vectorstore.py       # ChromaDB vector store
├── tools.py             # Agent tools (CID-10, stats, etc.)
├── ingestion.py         # Data ingestion utilities
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variables template
└── README.md            # This file
```

## Adding Custom Data

### Method 1: Using the API

```bash
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your DATASUS documentation here",
    "metadata": {"source": "Custom Doc", "system": "SIM"}
  }'
```

### Method 2: Python Script

```python
from agent import DATASUSAgent
from ingestion import DataIngestion

agent = DATASUSAgent()
ingestion = DataIngestion()

# Load from directory
docs = ingestion.load_from_directory("./data/datasus")
agent.add_knowledge(docs)

# Or load from text
docs = ingestion.load_from_text("Your text here", {"source": "Custom"})
agent.add_knowledge(docs)
```

## Example Queries

The agent can answer questions like:

- "Quantos homicídios aconteceram em São Paulo em 2023?"
- "Qual a taxa de mortalidade infantil no Brasil?"
- "Quais são os códigos CID-10 para diabetes?"
- "Como consultar dados do SIH/SUS?"
- "Quantos leitos de UTI existem no Rio de Janeiro?"
- "Gere um exemplo de consulta SQL para dados de mortalidade"

## DATASUS Systems

### SIM - Sistema de Informações sobre Mortalidade
- Mortality data since 1979
- Deaths by cause (CID-10)
- Demographic data

### SIH - Sistema de Informações Hospitalares
- Hospital admissions (SUS)
- Procedures and costs
- Length of stay

### CNES - Cadastro Nacional de Estabelecimentos de Saúde
- Health facilities registry
- Hospital beds
- Equipment and staff

### SINAN - Sistema de Informação de Agravos de Notificação
- Notifiable diseases
- Epidemiological surveillance

### SIA - Sistema de Informações Ambulatoriais
- Outpatient procedures
- Ambulatory care data

## Troubleshooting

### "Agent not initialized" error
- Check if API keys are set in `.env`
- Verify ChromaDB can create the persist directory

### "No API key configured for LLM"
- Add `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` to `.env`

### ChromaDB errors
- Delete `chroma_db/` directory and restart to rebuild

### Import errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`

## Development

### Running with auto-reload:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Testing the agent directly:
```python
from agent import DATASUSAgent

agent = DATASUSAgent()
result = agent.query("Qual é o sistema SIM?")
print(result["answer"])
```

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Resources

- [DATASUS Portal](http://datasus.saude.gov.br/)
- [LangChain Documentation](https://python.langchain.com/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
