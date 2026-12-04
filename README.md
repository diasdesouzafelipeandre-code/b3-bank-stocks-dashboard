# Dashboard de ações bancárias

Aplicação Python que consulta o Yahoo Finance e exibe gráficos dos preços de
fechamento de ações bancárias brasileiras em um dashboard local.

## Recursos

- Gráficos para os tickers bancários definidos em `bank_dashboard/tickers.py`.
- Seletor de período no cabeçalho do dashboard.
- Modal com informações da empresa ao selecionar um cartão.

O seletor oferece períodos de 1, 3 ou 6 meses, 1 ou 5 anos e todo o histórico.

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

Abra <http://127.0.0.1:8000> no navegador e use o seletor para escolher o
período dos gráficos. A escolha é enviada ao servidor como parâmetro na URL,
por exemplo `/?period=1y`. Clique em um cartão para abrir os detalhes do ticker.

Os gráficos e os indicadores de preço do modal usam o período selecionado.

## Visualização

### Dashboard e seletor de período

A imagem abaixo mostra o seletor no cabeçalho e os gráficos dos tickers. A
seleção padrão é de três meses.

![Dashboard com seletor de período](docs/images/dashboard-seletor-periodo.png)

### Modal de informações

Ao clicar em um cartão, o modal apresenta informações da empresa e indicadores
de preço.

![Modal com informações de um ticker](docs/images/dashboard-modal.png)

## Testes

```powershell
python -m unittest discover -s tests -v
```

## Estrutura do projeto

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
├── docs/
│   └── images/               # Capturas de tela do dashboard
├── tests/
│   └── test_dashboard.py     # Testes automatizados
├── main.py                   # Ponto de entrada
└── requirements.txt          # Dependências
```
