# Dashboard de ações bancárias

Aplicação Python que busca preços de fechamento de ações bancárias brasileiras
no Yahoo Finance e exibe gráficos dos últimos três meses em uma página web local.

## Requisitos

- Python 3.10 ou superior
- Acesso à internet para consultar o Yahoo Finance

## Instalação

No PowerShell, na pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Executar

```powershell
python main.py
```

Abra <http://127.0.0.1:8000> no navegador. Encerre o servidor com `Ctrl+C`.
Os gráficos são atualizados quando a página é carregada. Clique em um gráfico
para abrir uma janela modal com dados do ticker, setor, indústria, valor de
mercado e indicadores de preço dos últimos três meses.

## Testes

```powershell
python -m unittest discover -s tests -v
```

## Estrutura

```text
.
├── bank_dashboard/
│   ├── charts.py             # Consulta e criação dos gráficos
│   ├── more_info.py          # Informações complementares dos tickers
│   ├── tickers.py            # Símbolos negociados na B3
│   ├── web.py                # Servidor HTTP e montagem da página
│   ├── static/
│   │   ├── modal.js          # Interação e carregamento do modal
│   │   └── style.css         # Estilos da página e do modal
│   └── templates/
│       └── index.html        # Estrutura HTML do dashboard
├── tests/
│   └── test_dashboard.py     # Testes automatizados
├── main.py                   # Ponto de entrada
├── README.md                 # Documentação do projeto
└── requirements.txt          # Dependências
```
