"""
Tools for the DATASUS agent to interact with data and perform calculations.
"""
from typing import Optional, Dict, Any
import pandas as pd
from datetime import datetime


def get_datasus_statistics(
    system: str,
    state: Optional[str] = None,
    year: Optional[int] = None,
    indicator: Optional[str] = None
) -> str:
    """
    Get DATASUS statistics for a given system, state, year, and indicator.
    
    Args:
        system: DATASUS system (e.g., 'SIM', 'SIH', 'CNES', 'SINAN')
        state: Brazilian state code (e.g., 'SP', 'RJ', 'MG')
        year: Year for the data
        indicator: Specific indicator to retrieve
        
    Returns:
        String with formatted statistics
    """
    # This is a mock implementation. In production, this would query actual DATASUS databases
    
    systems_info = {
        "SIM": "Sistema de Informações sobre Mortalidade",
        "SIH": "Sistema de Informações Hospitalares",
        "CNES": "Cadastro Nacional de Estabelecimentos de Saúde",
        "SINAN": "Sistema de Informação de Agravos de Notificação",
        "SIA": "Sistema de Informações Ambulatoriais"
    }
    
    system_upper = system.upper()
    system_name = systems_info.get(system_upper, system_upper)
    
    result = f"### {system_name}\n\n"
    
    if state:
        result += f"**Estado:** {state}\n"
    if year:
        result += f"**Ano:** {year}\n"
    if indicator:
        result += f"**Indicador:** {indicator}\n"
    
    result += "\n**Nota:** Este é um exemplo. Para dados reais, conecte ao banco de dados do DATASUS."
    
    return result


def calculate_mortality_rate(deaths: int, population: int, multiplier: int = 100000) -> str:
    """
    Calculate mortality rate per population.
    
    Args:
        deaths: Number of deaths
        population: Total population
        multiplier: Rate per X inhabitants (default: 100,000)
        
    Returns:
        Formatted string with the calculated rate
    """
    if population == 0:
        return "Erro: População não pode ser zero."
    
    rate = (deaths / population) * multiplier
    return f"Taxa de mortalidade: {rate:.2f} por {multiplier:,} habitantes\n(Base: {deaths:,} óbitos / {population:,} habitantes)"


def search_cid10_code(search_term: str) -> str:
    """
    Search for CID-10 (International Classification of Diseases) codes.
    
    Args:
        search_term: Term to search in CID-10 codes
        
    Returns:
        String with matching CID-10 codes and descriptions
    """
    # Mock CID-10 data - in production, query from a complete database
    cid10_examples = {
        "murder": [
            ("X85-Y09", "Agressões (Homicídios)"),
            ("X93", "Agressão por meio de disparo de arma de fogo de mão"),
            ("X95", "Agressão por meio de disparo de outra arma de fogo"),
        ],
        "homicídio": [
            ("X85-Y09", "Agressões (Homicídios)"),
            ("X93", "Agressão por meio de disparo de arma de fogo de mão"),
        ],
        "diabetes": [
            ("E10-E14", "Diabetes mellitus"),
            ("E10", "Diabetes mellitus insulino-dependente"),
            ("E11", "Diabetes mellitus não-insulino-dependente"),
        ],
        "covid": [
            ("U07.1", "COVID-19, vírus identificado"),
            ("U07.2", "COVID-19, vírus não identificado"),
        ],
    }
    
    search_lower = search_term.lower()
    matches = []
    
    for key, codes in cid10_examples.items():
        if key in search_lower or search_lower in key:
            matches.extend(codes)
    
    if not matches:
        return f"Nenhum código CID-10 encontrado para: {search_term}\n\nSugestão: Refine sua busca ou consulte a base completa do CID-10."
    
    result = f"### Códigos CID-10 relacionados a '{search_term}':\n\n"
    for code, description in matches:
        result += f"- **{code}**: {description}\n"
    
    return result


def get_state_info(state_code: str) -> str:
    """
    Get information about a Brazilian state.
    
    Args:
        state_code: Two-letter state code (e.g., 'SP', 'RJ')
        
    Returns:
        String with state information
    """
    states = {
        "SP": {"name": "São Paulo", "region": "Sudeste", "capital": "São Paulo"},
        "RJ": {"name": "Rio de Janeiro", "region": "Sudeste", "capital": "Rio de Janeiro"},
        "MG": {"name": "Minas Gerais", "region": "Sudeste", "capital": "Belo Horizonte"},
        "BA": {"name": "Bahia", "region": "Nordeste", "capital": "Salvador"},
        "RS": {"name": "Rio Grande do Sul", "region": "Sul", "capital": "Porto Alegre"},
        "PR": {"name": "Paraná", "region": "Sul", "capital": "Curitiba"},
        "PE": {"name": "Pernambuco", "region": "Nordeste", "capital": "Recife"},
        "CE": {"name": "Ceará", "region": "Nordeste", "capital": "Fortaleza"},
        "PA": {"name": "Pará", "region": "Norte", "capital": "Belém"},
        "SC": {"name": "Santa Catarina", "region": "Sul", "capital": "Florianópolis"},
        "MA": {"name": "Maranhão", "region": "Nordeste", "capital": "São Luís"},
        "GO": {"name": "Goiás", "region": "Centro-Oeste", "capital": "Goiânia"},
        "AM": {"name": "Amazonas", "region": "Norte", "capital": "Manaus"},
        "ES": {"name": "Espírito Santo", "region": "Sudeste", "capital": "Vitória"},
        "PB": {"name": "Paraíba", "region": "Nordeste", "capital": "João Pessoa"},
        "RN": {"name": "Rio Grande do Norte", "region": "Nordeste", "capital": "Natal"},
        "MT": {"name": "Mato Grosso", "region": "Centro-Oeste", "capital": "Cuiabá"},
        "AL": {"name": "Alagoas", "region": "Nordeste", "capital": "Maceió"},
        "PI": {"name": "Piauí", "region": "Nordeste", "capital": "Teresina"},
        "DF": {"name": "Distrito Federal", "region": "Centro-Oeste", "capital": "Brasília"},
        "MS": {"name": "Mato Grosso do Sul", "region": "Centro-Oeste", "capital": "Campo Grande"},
        "SE": {"name": "Sergipe", "region": "Nordeste", "capital": "Aracaju"},
        "RO": {"name": "Rondônia", "region": "Norte", "capital": "Porto Velho"},
        "TO": {"name": "Tocantins", "region": "Norte", "capital": "Palmas"},
        "AC": {"name": "Acre", "region": "Norte", "capital": "Rio Branco"},
        "AP": {"name": "Amapá", "region": "Norte", "capital": "Macapá"},
        "RR": {"name": "Roraima", "region": "Norte", "capital": "Boa Vista"},
    }
    
    state_upper = state_code.upper()
    if state_upper not in states:
        return f"Estado '{state_code}' não encontrado. Use a sigla (ex: SP, RJ, MG)."
    
    info = states[state_upper]
    return f"**{info['name']} ({state_upper})**\n- Região: {info['region']}\n- Capital: {info['capital']}"


def format_query_example(system: str, query_type: str = "basic") -> str:
    """
    Generate SQL query examples for DATASUS systems.
    
    Args:
        system: DATASUS system (SIM, SIH, etc.)
        query_type: Type of query (basic, aggregated, temporal)
        
    Returns:
        Formatted SQL query example
    """
    queries = {
        "SIM": {
            "basic": """-- Consulta básica de óbitos por UF e ano
SELECT 
    uf,
    ano,
    COUNT(*) as total_obitos
FROM sim_obitos
WHERE ano BETWEEN 2020 AND 2023
GROUP BY uf, ano
ORDER BY uf, ano;""",
            "aggregated": """-- Óbitos por causa (capítulo CID-10)
SELECT 
    capitulo_cid10,
    COUNT(*) as total_obitos,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentual
FROM sim_obitos
WHERE ano = 2023
GROUP BY capitulo_cid10
ORDER BY total_obitos DESC;""",
        },
        "SIH": {
            "basic": """-- Internações por UF e ano
SELECT 
    uf,
    ano,
    COUNT(*) as total_internacoes,
    AVG(dias_permanencia) as media_permanencia
FROM sih_internacoes
WHERE ano BETWEEN 2020 AND 2023
GROUP BY uf, ano
ORDER BY uf, ano;""",
        },
        "CNES": {
            "basic": """-- Estabelecimentos e leitos por UF
SELECT 
    uf,
    COUNT(DISTINCT cnes) as estabelecimentos,
    SUM(leitos_totais) as total_leitos,
    SUM(leitos_uti) as total_leitos_uti
FROM cnes_estabelecimentos
WHERE competencia = '202312'
GROUP BY uf
ORDER BY uf;""",
        }
    }
    
    system_upper = system.upper()
    if system_upper in queries and query_type in queries[system_upper]:
        return f"### Exemplo de consulta SQL - {system_upper}\n\n```sql\n{queries[system_upper][query_type]}\n```"
    
    return f"Sistema '{system}' ou tipo de consulta '{query_type}' não disponível."
