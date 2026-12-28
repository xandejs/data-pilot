# Data Pilot

Painel de vendas em Python que também conversa: você pergunta em português e a IA responde com as métricas que o código calculou. O Python calcula, a IA só explica.

!![Painel de vendas](docs/painel.png)
![Conversa](docs/conversa.png)

## Como funciona

1. Os dados de `data/sales.csv` (amostra da aula) são limpos.
2. O **Painel** mostra as métricas e os gráficos, com filtro por categoria.
3. Na **Conversa**, o modelo escolhe qual função chamar para responder.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

No Windows, use `copy` no lugar de `cp`. Coloque sua chave do OpenRouter no `.env`; o painel funciona sem ela.

## Ferramentas do chat

Receita total, pedidos, ticket médio, produtos vendidos, clientes únicos, receita por cliente, cancelamento, receita perdida, receita por mês, receita por canal, top cidades e top produtos.

## Melhorias

Métricas e gráficos novos, além de perguntas por período.
