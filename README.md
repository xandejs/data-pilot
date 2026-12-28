# Data Pilot

Painel de vendas em Python que também conversa: você pergunta em português e um modelo de IA responde com as métricas que o código calculou.

**Regra do projeto: o Python calcula, a IA só explica.**

![Painel de vendas](docs/painel.png)

## De onde vêm os dados

`data/sales.csv` traz as 30 primeiras linhas do arquivo mostrado na aula, transcritas de um print. É uma **amostra**, não a base completa. A quantidade do pedido `PED-0015` estava coberta no print e ficou vazia. `preprocess.py` converte as datas (inválidas viram nulo), cria a coluna `mes`, padroniza o status, remove linhas duplicadas, cria a receita e salva `data_processed/sales_clean.csv` com `;` como separador e vírgula decimal. A venda com data inválida conta nos totais, mas não aparece no gráfico mensal nem em filtros por período.

## Instalar e rodar

Requer Python 3.11 ou mais recente.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
streamlit run app.py
```

No `.env`, coloque a sua chave do [OpenRouter](https://openrouter.ai) em `OPENROUTER_API_KEY`. O modelo padrão é `openrouter/free`, que tem limite de uso e pode falhar às vezes. Ao trocar de modelo, confira se ele suporta chamada de ferramentas. O painel funciona sem a chave.

## Ferramentas do modelo

Todas aceitam `categoria`, `inicio` e `fim` (AAAA-MM-DD), opcionais.

| Ferramenta | Responde |
|---|---|
| `receita_total` | Quanto foi faturado |
| `total_pedidos` | Quantos pedidos concluídos |
| `produtos_vendidos` | Quantas unidades saíram |
| `ticket_medio` | Receita por pedido |
| `clientes_unicos` | Quantos clientes compraram |
| `receita_por_cliente` | Receita média por cliente |
| `taxa_cancelamento` | Percentual de cancelados sobre todos os pedidos |
| `top_cidades` | Cidades que mais vendem (aceita `quantidade`) |
| `receita_perdida` | Valor dos pedidos cancelados |
| `receita_por_canal` | Receita de cada canal |
| `top_produtos` | Produtos com mais unidades vendidas (aceita `quantidade`) |
| `receita_por_mes` | Receita mês a mês |

Na conversa, o quadro "Cálculos usados" mostra a ferramenta chamada, os parâmetros e o resultado. Se o modelo responder sem chamar nenhuma, o app avisa.

## Melhorias implementadas

- Métrica nova: receita média por cliente.
- Métricas novas: receita perdida com cancelamentos e receita por canal.
- Gráficos novos: cinco cidades que mais vendem, receita por canal e cinco produtos mais vendidos.
- Intenção nova: ferramenta de ranking de cidades e filtro por período em todas as ferramentas.
- Documentação com print do painel.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `app.py` | Painel e conversa (Streamlit e Plotly) |
| `preprocess.py` | Limpeza dos dados |
| `metricas.py` | Cálculos |
| `ferramentas.py` | Descrição e execução das ferramentas |
| `agente.py` | Ciclo de chamada ao OpenRouter |
| `data_processed/` | Base limpa |
| `data/` | Base crua (amostra) e base limpa |
| `docs/` | Imagens |
| `tests/` | Testes |

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

Os testes usam um modelo simulado, sem chave e sem internet.

No GitHub, os testes rodam a cada envio (aba **Actions**).
