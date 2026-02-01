"""
LangChain agent for DATASUS queries with RAG capabilities.
"""
from typing import List, Optional, Dict, Any
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain.tools import Tool
from langchain.schema import Document

from config import settings
from vectorstore import VectorStore
from tools import (
    get_datasus_statistics,
    calculate_mortality_rate,
    search_cid10_code,
    get_state_info,
    format_query_example,
)


class DATASUSAgent:
    """Agent for answering questions about DATASUS data using RAG."""
    
    def __init__(self):
        """Initialize the DATASUS agent."""
        # Initialize LLM
        if settings.ANTHROPIC_API_KEY:
            self.llm = ChatAnthropic(
                model=settings.MODEL_NAME,
                temperature=settings.TEMPERATURE,
                anthropic_api_key=settings.ANTHROPIC_API_KEY,
            )
        elif settings.OPENAI_API_KEY:
            self.llm = ChatOpenAI(
                model=settings.MODEL_NAME,
                temperature=settings.TEMPERATURE,
                openai_api_key=settings.OPENAI_API_KEY,
            )
        else:
            raise ValueError("No API key configured for LLM")
        
        # Initialize vector store
        self.vector_store = VectorStore()
        
        # Create tools
        self.tools = self._create_tools()
        
        # Create agent
        self.agent = self._create_agent()
    
    def _create_tools(self) -> List[Tool]:
        """Create tools for the agent."""
        return [
            Tool(
                name="search_knowledge_base",
                func=self._search_knowledge_base,
                description=(
                    "Search the DATASUS knowledge base for relevant information. "
                    "Use this to find documentation, guidelines, data dictionaries, "
                    "and general information about DATASUS systems (SIM, SIH, CNES, SINAN, etc.). "
                    "Input should be a search query as a string."
                ),
            ),
            Tool(
                name="get_datasus_statistics",
                func=lambda query: get_datasus_statistics(
                    system=query.get("system", ""),
                    state=query.get("state"),
                    year=query.get("year"),
                    indicator=query.get("indicator"),
                ),
                description=(
                    "Get statistics from DATASUS systems. "
                    "Input should be a dict with keys: 'system' (required: SIM, SIH, CNES, etc.), "
                    "'state' (optional: SP, RJ, etc.), 'year' (optional: 2020, 2021, etc.), "
                    "'indicator' (optional: specific metric name)."
                ),
            ),
            Tool(
                name="calculate_mortality_rate",
                func=lambda query: calculate_mortality_rate(
                    deaths=query.get("deaths", 0),
                    population=query.get("population", 1),
                    multiplier=query.get("multiplier", 100000),
                ),
                description=(
                    "Calculate mortality rate per population. "
                    "Input should be a dict with keys: 'deaths' (number of deaths), "
                    "'population' (total population), 'multiplier' (optional, default 100000)."
                ),
            ),
            Tool(
                name="search_cid10_code",
                func=search_cid10_code,
                description=(
                    "Search for CID-10 (International Classification of Diseases) codes. "
                    "Useful for finding disease codes, causes of death codes, etc. "
                    "Input should be a search term as a string (e.g., 'diabetes', 'homicídio', 'covid')."
                ),
            ),
            Tool(
                name="get_state_info",
                func=get_state_info,
                description=(
                    "Get information about Brazilian states. "
                    "Input should be a two-letter state code (e.g., 'SP', 'RJ', 'MG')."
                ),
            ),
            Tool(
                name="format_query_example",
                func=lambda query: format_query_example(
                    system=query.get("system", ""),
                    query_type=query.get("query_type", "basic"),
                ),
                description=(
                    "Generate SQL query examples for DATASUS systems. "
                    "Input should be a dict with keys: 'system' (SIM, SIH, CNES, etc.), "
                    "'query_type' (optional: 'basic', 'aggregated', 'temporal')."
                ),
            ),
        ]
    
    def _search_knowledge_base(self, query: str) -> str:
        """Search the knowledge base using RAG."""
        try:
            results = self.vector_store.similarity_search_with_score(query, k=settings.TOP_K_RESULTS)
            
            if not results:
                return "Nenhuma informação relevante encontrada na base de conhecimento."
            
            formatted_results = "### Informações da Base de Conhecimento:\n\n"
            for i, (doc, score) in enumerate(results, 1):
                formatted_results += f"**Resultado {i}** (relevância: {1-score:.2f}):\n"
                formatted_results += f"{doc.page_content}\n"
                if doc.metadata:
                    formatted_results += f"_Fonte: {doc.metadata.get('source', 'Desconhecida')}_\n"
                formatted_results += "\n---\n\n"
            
            return formatted_results
        except Exception as e:
            return f"Erro ao buscar na base de conhecimento: {str(e)}"
    
    def _create_agent(self) -> AgentExecutor:
        """Create the LangChain agent."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", """Você é um assistente especializado em dados do DATASUS (Departamento de Informática do SUS).

Sua função é ajudar usuários a entender e consultar dados de saúde pública do Brasil, incluindo:
- SIM (Sistema de Informações sobre Mortalidade)
- SIH (Sistema de Informações Hospitalares)  
- CNES (Cadastro Nacional de Estabelecimentos de Saúde)
- SINAN (Sistema de Informação de Agravos de Notificação)
- SIA (Sistema de Informações Ambulatoriais)

Use as ferramentas disponíveis para:
1. Buscar informações na base de conhecimento
2. Obter estatísticas específicas
3. Calcular taxas e indicadores
4. Buscar códigos CID-10
5. Fornecer informações sobre estados brasileiros
6. Gerar exemplos de consultas SQL

Sempre forneça respostas:
- Claras e objetivas
- Com dados quando disponíveis
- Com fontes quando possível
- Em português brasileiro
- Com formatação adequada (use Markdown)

Se não tiver certeza sobre alguma informação, seja honesto e sugira onde o usuário pode encontrar dados mais precisos."""),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        agent = create_tool_calling_agent(self.llm, self.tools, prompt)
        
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=5,
        )
    
    def query(self, question: str, chat_history: Optional[List] = None) -> Dict[str, Any]:
        """
        Query the agent with a question.
        
        Args:
            question: The user's question
            chat_history: Optional chat history
            
        Returns:
            Dict with 'answer' and optionally 'sources'
        """
        try:
            result = self.agent.invoke({
                "input": question,
                "chat_history": chat_history or [],
            })
            
            return {
                "answer": result.get("output", "Desculpe, não consegui processar sua pergunta."),
                "sources": self._extract_sources(result),
            }
        except Exception as e:
            return {
                "answer": f"Erro ao processar a pergunta: {str(e)}",
                "sources": [],
            }
    
    def _extract_sources(self, result: Dict[str, Any]) -> List[str]:
        """Extract sources from agent result."""
        sources = []
        
        # Extract from intermediate steps if available
        if "intermediate_steps" in result:
            for step in result["intermediate_steps"]:
                if len(step) > 1 and isinstance(step[1], str):
                    if "Fonte:" in step[1] or "source" in step[1].lower():
                        sources.append(step[1])
        
        return sources if sources else ["Base de Conhecimento DATASUS"]
    
    def add_knowledge(self, documents: List[Document]) -> int:
        """
        Add documents to the knowledge base.
        
        Args:
            documents: List of documents to add
            
        Returns:
            Number of documents added
        """
        self.vector_store.add_documents(documents)
        return len(documents)
    
    def get_knowledge_count(self) -> int:
        """Get the number of documents in the knowledge base."""
        return self.vector_store.get_collection_count()
