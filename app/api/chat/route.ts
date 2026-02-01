import { NextResponse } from "next/server";

type ChatRequest = {
  message: string;
  conversationId?: string;
};

// Configuration for Python backend
const PYTHON_API_URL = process.env.PYTHON_API_URL || "http://localhost:8000";
const USE_PYTHON_BACKEND = process.env.USE_PYTHON_BACKEND === "true";

function createId() {
  return `${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

async function queryPythonBackend(message: string) {
  try {
    const response = await fetch(`${PYTHON_API_URL}/api/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ message }),
    });

    if (!response.ok) {
      throw new Error(`Python backend returned ${response.status}`);
    }

    const data = await response.json();
    return {
      content: data.content,
      sources: data.sources || ["Base de Conhecimento DATASUS"],
    };
  } catch (error) {
    console.error("Error querying Python backend:", error);
    // Fallback to mock if backend is unavailable
    return mockAnswer(message);
  }
}

function mockAnswer(message: string) {
  const msg = message.toLowerCase();

  const sources = [
    "DATASUS / SIH-SUS (2022)",
    "DATASUS / SIM (2021)",
    "DATASUS / CNES (2023)",
  ];

  if (msg.includes("mortal") || msg.includes("óbito") || msg.includes("obito")) {
    return {
      content:
        "### Síntese (mortalidade)\n\nCom base em padrões típicos do **SIM** (Sistema de Informações sobre Mortalidade), é comum observar:\n- **Concentração etária**: maior participação em faixas etárias avançadas para causas crônicas.\n- **Variação regional**: diferenças relevantes entre UFs e capitais, influenciadas por perfil demográfico e acesso.\n\n### Indicadores-chave (exemplo)\n\n| Indicador | Valor (exemplo) |\n|---|---:|\n| Óbitos (total) | 12.345 |\n| Taxa bruta (por 100 mil) | 78,9 |\n| Proporção causas evitáveis | 21,4% |\n\n### Consulta (exemplo)\n\n```sql\n-- Exemplo ilustrativo (não é consulta oficial)\nSELECT uf, ano, COUNT(*) AS obitos\nFROM sim_obitos\nWHERE ano BETWEEN 2019 AND 2023\nGROUP BY uf, ano\nORDER BY uf, ano;\n```\n\n> Observação: para análises finais, é necessário confirmar definições (CID-10, recortes etários, padronização e população de referência).",
      sources,
    };
  }

  if (msg.includes("intern") || msg.includes("sih") || msg.includes("hospital")) {
    return {
      content:
        "### Síntese (internações)\n\nNo **SIH/SUS**, uma análise típica de internações considera:\n- **Taxa de internação** por 10 mil habitantes\n- **Tempo médio de permanência**\n- **Custo médio** e **valor total**\n\n### Indicadores-chave (exemplo)\n\n| Indicador | Valor (exemplo) |\n|---|---:|\n| Internações | 98.765 |\n| Taxa (por 10 mil) | 54,2 |\n| Permanência média (dias) | 4,8 |\n| Custo médio (R$) | 1.230,50 |\n\n### Consulta (exemplo)\n\n```sql\n-- Exemplo ilustrativo (não é consulta oficial)\nSELECT uf, ano,\n       COUNT(*) AS internacoes,\n       AVG(permanencia_dias) AS permanencia_media\nFROM sih_internacoes\nWHERE ano BETWEEN 2019 AND 2023\nGROUP BY uf, ano\nORDER BY uf, ano;\n```",
      sources,
    };
  }

  if (msg.includes("cnes") || msg.includes("leito") || msg.includes("estabelec")) {
    return {
      content:
        "### Síntese (capacidade instalada)\n\nPara **CNES**, é comum consolidar:\n- **Estabelecimentos** por tipo\n- **Leitos** (clínicos, UTI, etc.)\n- **Profissionais** (vínculos/categorias)\n\n### Indicadores-chave (exemplo)\n\n| Indicador | Valor (exemplo) |\n|---|---:|\n| Estabelecimentos | 2.345 |\n| Leitos totais | 18.900 |\n| Leitos UTI | 1.250 |\n\n### Consulta (exemplo)\n\n```sql\nSELECT uf, competencia,\n       SUM(leitos_totais) AS leitos,\n       SUM(leitos_uti) AS leitos_uti\nFROM cnes_leitos\nWHERE competencia BETWEEN '202301' AND '202312'\nGROUP BY uf, competencia\nORDER BY uf, competencia;\n```",
      sources,
    };
  }

  return {
    content:
      "### Síntese\n\nPosso ajudar com **indicadores**, **séries temporais** e **comparações regionais** com base em padrões de uso do DATASUS.\n\nDiga:\n- **Sistema** (SIH/SUS, SIM, CNES, SIA/SUS)\n- **Período** (ano/competência)\n- **Recorte geográfico** (Brasil/UF/município)\n- **Indicador** (taxa, total, proporção, tendência)\n\n### Exemplo de resposta estruturada\n\n| Campo | Valor |\n|---|---|\n| Sistema | SIH/SUS |\n| Período | 2019–2023 |\n| Recorte | RJ |\n| Métrica | Taxa por 10 mil |\n\n```sql\n-- Exemplo ilustrativo (não é consulta oficial)\nSELECT ano, SUM(valor) AS total\nFROM fato\nGROUP BY ano\nORDER BY ano;\n```",
    sources,
  };
}

export async function POST(req: Request) {
  const url = new URL(req.url);
  const stream = url.searchParams.get("stream") === "1";
  const payload = (await req.json()) as ChatRequest;

  // Use Python backend if enabled, otherwise use mock
  const { content, sources } = USE_PYTHON_BACKEND
    ? await queryPythonBackend(payload.message ?? "")
    : mockAnswer(payload.message ?? "");
    
  const createdAt = new Date().toISOString();
  const id = createId();

  if (!stream) {
    return NextResponse.json({
      id,
      role: "assistant",
      content,
      sources,
      createdAt,
    });
  }

  const encoder = new TextEncoder();
  const s = new TransformStream();
  const writer = s.writable.getWriter();

  const send = async (data: unknown) => {
    await writer.write(encoder.encode(`data: ${JSON.stringify(data)}\n\n`));
  };

  const close = async () => {
    await writer.write(encoder.encode("data: [DONE]\n\n"));
    await writer.close();
  };

  (async () => {
    try {
      await send({ type: "status", label: "Consultando bases do DATASUS…" });

      const chunks = chunkText(content, 180);
      for (const c of chunks) {
        await send({ type: "delta", content: c });
        await sleep(35);
      }

      await send({ type: "sources", sources });
      await close();
    } catch {
      try {
        await close();
      } catch {
        // ignore
      }
    }
  })();

  return new Response(s.readable, {
    headers: {
      "content-type": "text/event-stream; charset=utf-8",
      "cache-control": "no-cache, no-transform",
      connection: "keep-alive",
    },
  });
}

function chunkText(text: string, size: number) {
  const out: string[] = [];
  let i = 0;
  while (i < text.length) {
    out.push(text.slice(i, i + size));
    i += size;
  }
  return out;
}

function sleep(ms: number) {
  return new Promise((r) => setTimeout(r, ms));
}

