# Data Pilot

Aplicação de análise de vendas com painel interativo e chat em linguagem natural. O Python/pandas realiza todos os cálculos; o modelo de IA apenas escolhe ferramentas e explica os resultados retornados, evitando respostas numéricas inventadas.

## Funcionalidades

- Painel com receita total, pedidos concluídos, ticket médio e clientes únicos.
- Filtros globais por categoria e período.
- Dashboard executivo com cards de KPI, evolução mensal da receita, mix por categoria e ranking das cinco cidades.
- Interface redesenhada com identidade visual profissional em tema escuro.
- Indicadores extras: receita média por cliente e taxa de cancelamento.
- Chat com chamada de ferramentas (function calling) via OpenRouter.
- Ferramenta de consulta por intervalo de datas.

## Dados

O projeto inclui `data/sales.csv` como **base fictícia de demonstração**. Substitua pelo seu arquivo mantendo as colunas:

`order_id, order_date, customer_id, category, city, status, quantity, unit_price`

Status aceitos incluem `completed`/`concluído`/`entregue`, `cancelled`/`cancelado` e `pending`/`pendente`. A aplicação padroniza os status, remove linhas sem identificadores/data, elimina pedidos duplicados por `order_id`, cria `revenue = quantity * unit_price` e salva `data/sales_clean.csv` com `;` como separador e `,` como decimal.

**Regra de negócio:** receita, pedidos, ticket médio, clientes únicos, receita por mês, cidades e receita média por cliente consideram apenas pedidos concluídos. A taxa de cancelamento é calculada como pedidos cancelados divididos pelo total de pedidos únicos (todos os status).

## Instalação

Requer Python 3.10 ou superior.

### Windows (Git Bash ou PowerShell)

```bash
git clone https://github.com/frn05/data-pilot.git
cd data-pilot
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env
```

Abra o `.env` e coloque sua chave em `OPENROUTER_API_KEY`. Você pode manter `OPENROUTER_MODEL=openrouter/free`. Gere a chave em https://openrouter.ai/.

No Windows PowerShell, para ativar o ambiente virtual use:
```powershell
.\.venv\Scripts\Activate.ps1
```

## Executar

```bash
streamlit run app.py
```

O Streamlit abrirá o endereço local exibido no terminal (normalmente http://localhost:8501).

## Ferramentas disponíveis ao modelo

| Ferramenta | O que retorna |
|---|---|
| `sales_summary` | Receita, pedidos concluídos, ticket médio e clientes únicos |
| `monthly_revenue` | Receita agrupada por mês |
| `top_cities` | Ranking de cidades por receita; aceita `limit` |
| `revenue_per_customer` | Receita média por cliente |
| `cancellation_rate` | Taxa de cancelamento |
| `period_summary` | Resumo de vendas entre duas datas |

O modelo recebe as descrições e parâmetros das ferramentas. O código executa a função Python solicitada e envia o resultado ao modelo para redigir a resposta. Os dados filtrados no painel também são usados no chat.

## Melhoria escolhida

Além do escopo básico, foram adicionados:
1. Receita média por cliente.
2. Gráfico das cinco cidades com maior receita.
3. Intenção com parâmetros: resumo entre `start_date` e `end_date`.

## Estrutura

```text
data-pilot/
├── app.py
├── data/
│   └── sales.csv
├── src/
│   ├── __init__.py
│   ├── agent.py
│   ├── data.py
│   └── metrics.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Segurança e limitações

- Nunca publique o `.env`; o `.gitignore` já o exclui. Versione apenas `.env.example`.
- `openrouter/free` depende de disponibilidade, limites e suporte a tool calling dos modelos gratuitos disponíveis. Se houver erro, selecione no OpenRouter um modelo que suporte chamadas de ferramentas e atualize `OPENROUTER_MODEL` no `.env`.
- O CSV incluído é demonstrativo, não representa dados reais de uma empresa.
