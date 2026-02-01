"""
Data ingestion utilities for loading DATASUS documentation and data into the vector store.
"""
import os
from typing import List
from pathlib import Path
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

from config import settings


class DataIngestion:
    """Handles data ingestion into the vector store."""
    
    def __init__(self):
        """Initialize the data ingestion."""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
        )
    
    def create_sample_documents(self) -> List[Document]:
        """
        Create sample DATASUS documentation.
        This should be replaced with actual DATASUS documentation in production.
        """
        documents = [
            Document(
                page_content="""
# Sistema de Informações sobre Mortalidade (SIM)

O SIM é o sistema oficial do Ministério da Saúde para coleta de dados sobre óbitos no Brasil.

## Principais características:
- Registro de óbitos por meio da Declaração de Óbito (DO)
- Cobertura nacional
- Dados por município, estado e região
- Classificação por CID-10 (Classificação Internacional de Doenças)

## Indicadores principais:
- Taxa de mortalidade geral
- Taxa de mortalidade infantil
- Taxa de mortalidade materna
- Mortalidade por causas específicas
- Anos potenciais de vida perdidos (APVP)

## Variáveis disponíveis:
- Dados demográficos: idade, sexo, raça/cor, escolaridade
- Dados de residência: município, estado, região
- Causa básica do óbito (CID-10)
- Causas associadas
- Local de ocorrência do óbito
- Data do óbito
                """,
                metadata={"source": "Documentação SIM", "system": "SIM"}
            ),
            Document(
                page_content="""
# Sistema de Informações Hospitalares (SIH/SUS)

O SIH processa informações sobre internações hospitalares financiadas pelo SUS.

## Principais características:
- Dados de Autorização de Internação Hospitalar (AIH)
- Informações sobre procedimentos realizados
- Custos das internações
- Tempo de permanência

## Indicadores principais:
- Taxa de internação hospitalar
- Média de permanência
- Taxa de mortalidade hospitalar
- Custo médio das internações
- Proporção de internações por especialidade

## Variáveis disponíveis:
- Dados do paciente: idade, sexo, município de residência
- Dados da internação: data entrada/saída, dias de permanência
- Procedimento principal e secundários
- Diagnóstico principal e secundários (CID-10)
- Valores pagos
- Motivo da saída (alta, óbito, transferência)
                """,
                metadata={"source": "Documentação SIH", "system": "SIH"}
            ),
            Document(
                page_content="""
# Cadastro Nacional de Estabelecimentos de Saúde (CNES)

O CNES é o sistema de cadastro de todos os estabelecimentos de saúde no Brasil.

## Principais características:
- Cadastro de estabelecimentos públicos e privados
- Informações sobre estrutura física
- Equipamentos disponíveis
- Recursos humanos
- Serviços oferecidos

## Tipos de estabelecimentos:
- Hospitais gerais e especializados
- Unidades Básicas de Saúde (UBS)
- Clínicas especializadas
- Laboratórios
- Unidades de pronto atendimento (UPA)
- SAMU

## Informações disponíveis:
- Localização e dados de contato
- Tipo de estabelecimento
- Natureza jurídica (público/privado)
- Leitos disponíveis (total, UTI, etc.)
- Equipamentos (tomógrafos, ressonância, etc.)
- Profissionais por categoria
- Serviços e especialidades
                """,
                metadata={"source": "Documentação CNES", "system": "CNES"}
            ),
            Document(
                page_content="""
# CID-10: Classificação Internacional de Doenças

A CID-10 é utilizada para codificar doenças e causas de morte no Brasil.

## Estrutura:
- Capítulos: grandes grupos de doenças (I a XXII)
- Categorias: códigos de 3 caracteres (ex: A00-B99)
- Subcategorias: códigos de 4 caracteres (ex: A00.0)

## Principais capítulos:

### Capítulo I (A00-B99): Doenças infecciosas e parasitárias
- Tuberculose, HIV/AIDS, hepatites virais, etc.

### Capítulo II (C00-D48): Neoplasias
- Tumores malignos e benignos

### Capítulo IX (I00-I99): Doenças do aparelho circulatório
- Infarto, AVC, hipertensão, etc.

### Capítulo X (J00-J99): Doenças do aparelho respiratório
- Pneumonia, asma, DPOC, etc.

### Capítulo XX (V01-Y98): Causas externas
- Acidentes, homicídios, suicídios

## Causas externas de mortalidade:
- X85-Y09: Agressões (homicídios)
- X60-X84: Lesões autoprovocadas (suicídios)
- V01-V99: Acidentes de transporte
- W00-X59: Outras causas externas acidentais
                """,
                metadata={"source": "Documentação CID-10", "system": "Geral"}
            ),
            Document(
                page_content="""
# Estados e Regiões do Brasil

## Região Norte:
- AC (Acre) - Capital: Rio Branco
- AP (Amapá) - Capital: Macapá
- AM (Amazonas) - Capital: Manaus
- PA (Pará) - Capital: Belém
- RO (Rondônia) - Capital: Porto Velho
- RR (Roraima) - Capital: Boa Vista
- TO (Tocantins) - Capital: Palmas

## Região Nordeste:
- AL (Alagoas) - Capital: Maceió
- BA (Bahia) - Capital: Salvador
- CE (Ceará) - Capital: Fortaleza
- MA (Maranhão) - Capital: São Luís
- PB (Paraíba) - Capital: João Pessoa
- PE (Pernambuco) - Capital: Recife
- PI (Piauí) - Capital: Teresina
- RN (Rio Grande do Norte) - Capital: Natal
- SE (Sergipe) - Capital: Aracaju

## Região Sudeste:
- ES (Espírito Santo) - Capital: Vitória
- MG (Minas Gerais) - Capital: Belo Horizonte
- RJ (Rio de Janeiro) - Capital: Rio de Janeiro
- SP (São Paulo) - Capital: São Paulo

## Região Sul:
- PR (Paraná) - Capital: Curitiba
- RS (Rio Grande do Sul) - Capital: Porto Alegre
- SC (Santa Catarina) - Capital: Florianópolis

## Região Centro-Oeste:
- DF (Distrito Federal) - Capital: Brasília
- GO (Goiás) - Capital: Goiânia
- MT (Mato Grosso) - Capital: Cuiabá
- MS (Mato Grosso do Sul) - Capital: Campo Grande
                """,
                metadata={"source": "Geografia do Brasil", "system": "Geral"}
            ),
            Document(
                page_content="""
# Como consultar dados do DATASUS

## 1. Portal DATASUS (datasus.saude.gov.br)
- TabNet: ferramenta web para consultas tabulares
- Acesso a bases de dados públicas
- Exportação em diversos formatos (CSV, XLS, etc.)

## 2. Sistemas disponíveis:
- **SIM**: Dados de mortalidade desde 1979
- **SIH**: Internações hospitalares SUS desde 1992
- **CNES**: Cadastro de estabelecimentos (atualizado mensalmente)
- **SINAN**: Doenças de notificação compulsória
- **SIA**: Procedimentos ambulatoriais
- **SINASC**: Nascidos vivos

## 3. Ferramentas de análise:
- **TabWin**: software para análise local
- **TabNet**: consultas online
- **R/Python**: pacotes para download automatizado
  - microdatasus (R)
  - pysus (Python)

## 4. Boas práticas:
- Sempre verificar a competência (mês/ano) dos dados
- Atenção à cobertura e completude das variáveis
- Considerar subnotificação em alguns sistemas
- Usar população IBGE para cálculo de taxas
- Padronizar taxas quando comparar regiões diferentes
                """,
                metadata={"source": "Guia de consulta DATASUS", "system": "Geral"}
            ),
            Document(
                page_content="""
# Indicadores de Saúde mais utilizados

## Mortalidade:
1. **Taxa de mortalidade geral**: (óbitos / população) × 1.000
2. **Taxa de mortalidade infantil**: (óbitos < 1 ano / nascidos vivos) × 1.000
3. **Taxa de mortalidade materna**: (óbitos maternos / nascidos vivos) × 100.000
4. **Taxa de mortalidade por causas específicas**: (óbitos por causa / população) × 100.000

## Morbidade hospitalar:
1. **Taxa de internação**: (internações / população) × 1.000
2. **Média de permanência**: dias de internação / número de internações
3. **Taxa de mortalidade hospitalar**: (óbitos hospitalares / internações) × 100

## Estrutura de serviços:
1. **Leitos por habitante**: total de leitos / população × 1.000
2. **Estabelecimentos por habitante**: estabelecimentos / população × 10.000
3. **Cobertura de serviços**: população coberta / população total × 100

## Anos de referência:
- Sempre especificar o ano dos dados
- Para tendências, usar séries históricas de pelo menos 5 anos
- Atenção a mudanças metodológicas entre anos
                """,
                metadata={"source": "Indicadores de Saúde", "system": "Geral"}
            ),
        ]
        
        # Split documents into chunks
        chunked_docs = []
        for doc in documents:
            chunks = self.text_splitter.split_documents([doc])
            chunked_docs.extend(chunks)
        
        return chunked_docs
    
    def load_from_directory(self, directory: str) -> List[Document]:
        """
        Load documents from a directory.
        
        Args:
            directory: Path to directory containing documents
            
        Returns:
            List of Document objects
        """
        documents = []
        path = Path(directory)
        
        if not path.exists():
            return []
        
        # Support for common file formats
        for ext in ['*.txt', '*.md', '*.csv']:
            for file_path in path.rglob(ext):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        doc = Document(
                            page_content=content,
                            metadata={
                                "source": str(file_path),
                                "filename": file_path.name,
                            }
                        )
                        documents.append(doc)
                except Exception as e:
                    print(f"Error loading {file_path}: {e}")
        
        # Split documents into chunks
        if documents:
            documents = self.text_splitter.split_documents(documents)
        
        return documents
    
    def load_from_text(self, text: str, metadata: dict = None) -> List[Document]:
        """
        Create documents from text.
        
        Args:
            text: Text content
            metadata: Optional metadata dict
            
        Returns:
            List of Document objects
        """
        doc = Document(
            page_content=text,
            metadata=metadata or {}
        )
        return self.text_splitter.split_documents([doc])
