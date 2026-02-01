#!/usr/bin/env python
"""
Utility script to initialize and test the DATASUS RAG system.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from agent import DATASUSAgent
from ingestion import DataIngestion
from config import settings


def initialize_knowledge_base():
    """Initialize the knowledge base with sample documents."""
    print("Initializing DATASUS RAG system...")
    print(f"Using model: {settings.MODEL_NAME}")
    print(f"ChromaDB directory: {settings.CHROMA_PERSIST_DIRECTORY}")
    
    try:
        # Create agent
        print("\n1. Creating agent...")
        agent = DATASUSAgent()
        
        # Check current count
        current_count = agent.get_knowledge_count()
        print(f"   Current documents in knowledge base: {current_count}")
        
        # Add sample documents if empty
        if current_count == 0:
            print("\n2. Loading sample DATASUS documentation...")
            ingestion = DataIngestion()
            sample_docs = ingestion.create_sample_documents()
            
            print(f"   Created {len(sample_docs)} document chunks")
            
            print("\n3. Adding documents to vector store...")
            agent.add_knowledge(sample_docs)
            
            final_count = agent.get_knowledge_count()
            print(f"   ✓ Successfully added documents!")
            print(f"   Total documents in knowledge base: {final_count}")
        else:
            print("   ✓ Knowledge base already initialized")
        
        return agent
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return None


def test_queries(agent: DATASUSAgent):
    """Test the agent with sample queries."""
    test_questions = [
        "O que é o sistema SIM?",
        "Quais são os códigos CID-10 para homicídio?",
        "Como calcular a taxa de mortalidade?",
        "Quais indicadores estão disponíveis no SIH?",
    ]
    
    print("\n" + "="*70)
    print("Testing Agent with Sample Queries")
    print("="*70)
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n--- Query {i} ---")
        print(f"Q: {question}")
        print("-" * 70)
        
        try:
            result = agent.query(question)
            print(f"A: {result['answer'][:300]}...")
            if result.get('sources'):
                print(f"\nSources: {', '.join(result['sources'][:2])}")
        except Exception as e:
            print(f"Error: {e}")
        
        print()


def interactive_mode(agent: DATASUSAgent):
    """Interactive query mode."""
    print("\n" + "="*70)
    print("Interactive Mode - Ask questions about DATASUS")
    print("="*70)
    print("Type 'exit' or 'quit' to stop\n")
    
    while True:
        try:
            question = input("Q: ").strip()
            
            if question.lower() in ['exit', 'quit', 'q']:
                print("Exiting...")
                break
            
            if not question:
                continue
            
            print("\nProcessing...\n")
            result = agent.query(question)
            
            print(f"A: {result['answer']}\n")
            
            if result.get('sources'):
                print(f"Sources: {', '.join(result['sources'])}\n")
            
            print("-" * 70 + "\n")
            
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}\n")


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="DATASUS RAG System Utility")
    parser.add_argument(
        '--mode',
        choices=['init', 'test', 'interactive', 'all'],
        default='all',
        help='Mode to run (default: all)'
    )
    
    args = parser.parse_args()
    
    print("="*70)
    print("DATASUS RAG System")
    print("="*70)
    
    # Initialize
    if args.mode in ['init', 'all']:
        agent = initialize_knowledge_base()
        if agent is None:
            print("\n✗ Failed to initialize. Please check your configuration.")
            sys.exit(1)
    else:
        try:
            agent = DATASUSAgent()
        except Exception as e:
            print(f"\n✗ Error creating agent: {e}")
            sys.exit(1)
    
    # Test
    if args.mode in ['test', 'all']:
        test_queries(agent)
    
    # Interactive
    if args.mode in ['interactive', 'all']:
        interactive_mode(agent)
    
    print("\n✓ Done!")


if __name__ == "__main__":
    main()
