# Data Pilot

Painel de vendas em Python que também conversa: você pergunta em português e um modelo de IA responde com as métricas que o código calculou.

**Regra do projeto: o Python calcula, a IA explica.**

!\[Painel de vendas](docs/painel.png)

## De onde vêm os dados

A base é **fictícia**, gerada por `gerar\_dados.py` com semente fixa, com as mesmas colunas do `sales.csv` mostrado na aula. `preparo.py` converte as datas, padroniza o status, remove duplicados e linhas com data ou número inválido, cria a coluna de receita e salva `data/sales\_limpo.csv` com `;` como separador e vírgula decimal.

## Instalar e rodar

Requer Python 3.11 ou mais recente.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
streamlit run app.py
```

No `.env`, coloque a sua chave do [OpenRouter](https://openrouter.ai) em `OPENROUTER\_API\_KEY`. O modelo padrão é `openrouter/free`, que tem limite de uso e pode falhar às vezes. Ao trocar de modelo, confira se ele suporta chamada de ferramentas. O painel funciona sem a chave.

## Ferramentas do modelo

Todas aceitam `categoria`, `inicio` e `fim` (AAAA-MM-DD), opcionais.

|Ferramenta|Responde|
|-|-|
|`receita\_total`|Quanto foi faturado|
|`total\_pedidos`|Quantos pedidos concluídos|
|`ticket\_medio`|Receita por pedido|
|`clientes\_unicos`|Quantos clientes compraram|
|`receita\_por\_cliente`|Receita média por cliente|
|`taxa\_cancelamento`|Percentual de cancelados sobre todos os pedidos|
|`top\_cidades`|Cidades que mais vendem (aceita `quantidade`)|
|`receita\_por\_mes`|Receita mês a mês|

Na conversa, o quadro "Cálculos usados" mostra a ferramenta chamada, os parâmetros e o resultado. Se o modelo responder sem chamar nenhuma, o app avisa.

## Melhorias implementadas

* Métrica nova: receita média por cliente.
* Gráfico novo: as cinco cidades que mais vendem.
* Intenção nova: ferramenta de ranking de cidades e filtro por período em todas as ferramentas.
* Documentação com print do painel.

## Estrutura

|Caminho|Conteúdo|
|-|-|
|`app.py`|Painel e conversa (Streamlit e Plotly)|
|`preparo.py`|Limpeza dos dados|
|`metricas.py`|Cálculos|
|`ferramentas.py`|Descrição e execução das ferramentas|
|`agente.py`|Ciclo de chamada ao OpenRouter|
|`gerar\_dados.py`|Gerador da base fictícia|
|`data/`|Base crua e base limpa|
|`docs/`|Imagens|
|`tests/`|Testes|

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

Os testes usam um modelo simulado, sem chave e sem internet.

No GitHub, os testes rodam a cada envio (aba **Actions**).

