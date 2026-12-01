import json
import os
from dotenv import load_dotenv
from openai import OpenAI
from src.metrics import (
    get_summary, get_monthly_revenue, get_revenue_by_city,
    get_revenue_per_customer, get_cancellation_rate, get_revenue_for_period
)

load_dotenv()

SYSTEM_PROMPT = """Você é o Data Pilot, um assistente de análise de vendas.
Responda sempre em português brasileiro, de forma objetiva.
REGRA FUNDAMENTAL: não estime, invente ou calcule números mentalmente. Para qualquer número,
chame uma ferramenta disponível. Use somente os resultados retornados pelas ferramentas.
Explique o resultado em linguagem simples. Se a pergunta não puder ser respondida pelos dados,
diga isso claramente. Os indicadores de receita, pedidos e ticket consideram somente pedidos concluídos.
A taxa de cancelamento considera cancelados / todos os pedidos únicos.
"""

def _tool_definitions():
    return [
        {"type":"function","function":{"name":"sales_summary","description":"Retorna receita total, pedidos concluídos, ticket médio e clientes únicos para os dados filtrados.","parameters":{"type":"object","properties":{},"required":[]}}},
        {"type":"function","function":{"name":"monthly_revenue","description":"Retorna a receita de cada mês, considerando pedidos concluídos.","parameters":{"type":"object","properties":{},"required":[]}}},
        {"type":"function","function":{"name":"top_cities","description":"Retorna as cidades com maior receita de pedidos concluídos.","parameters":{"type":"object","properties":{"limit":{"type":"integer","description":"Quantidade de cidades, máximo 10","minimum":1,"maximum":10}},"required":[]}}},
        {"type":"function","function":{"name":"revenue_per_customer","description":"Retorna a receita média por cliente único, considerando pedidos concluídos.","parameters":{"type":"object","properties":{},"required":[]}}},
        {"type":"function","function":{"name":"cancellation_rate","description":"Retorna a taxa de cancelamento em percentual.","parameters":{"type":"object","properties":{},"required":[]}}},
        {"type":"function","function":{"name":"period_summary","description":"Calcula receita, pedidos, ticket médio e clientes únicos em um intervalo de datas inclusivo.","parameters":{"type":"object","properties":{"start_date":{"type":"string","description":"Data inicial YYYY-MM-DD"},"end_date":{"type":"string","description":"Data final YYYY-MM-DD"}},"required":["start_date","end_date"]}}}
    ]

def _execute_tool(name, args, df):
    if name == "sales_summary":
        return get_summary(df)
    if name == "monthly_revenue":
        return get_monthly_revenue(df).to_dict(orient="records")
    if name == "top_cities":
        limit = max(1, min(int(args.get("limit", 5)), 10))
        return get_revenue_by_city(df, limit).to_dict(orient="records")
    if name == "revenue_per_customer":
        return {"revenue_per_customer": get_revenue_per_customer(df)}
    if name == "cancellation_rate":
        return {"cancellation_rate_percent": get_cancellation_rate(df)}
    if name == "period_summary":
        return get_revenue_for_period(df, args["start_date"], args["end_date"])
    raise ValueError(f"Ferramenta desconhecida: {name}")

def ask_data_pilot(question, df):
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY não configurada no .env")
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    tools = _tool_definitions()
    messages = [{"role":"system","content":SYSTEM_PROMPT},
                {"role":"user","content":question}]
    response = client.chat.completions.create(model=model, messages=messages, tools=tools, tool_choice="auto")
    message = response.choices[0].message
    if not message.tool_calls:
        return message.content or "Não consegui identificar uma consulta adequada. Tente reformular."
    messages.append(message)
    for call in message.tool_calls:
        args = json.loads(call.function.arguments or "{}")
        result = _execute_tool(call.function.name, args, df)
        messages.append({"role":"tool","tool_call_id":call.id,"name":call.function.name,
                         "content":json.dumps(result, ensure_ascii=False, default=str)})
    final = client.chat.completions.create(model=model, messages=messages)
    return final.choices[0].message.content or "A consulta foi executada, mas não recebi uma explicação do modelo."
