# Dados

O dataset **não** é versionado neste repositório. Para executar o notebook:

1. Baixe a versão em CSV do **HTTP Dataset CSIC 2010** (no Kaggle, procure por *CSIC 2010 Web Application Attacks*; o arquivo costuma se chamar `csic_database.csv`). Respeite as condições de uso da fonte.
2. Salve o arquivo como `data/csic_database.csv`.

Outro caminho também funciona, definido pela variável de ambiente `CSIC_PATH`:

```bash
CSIC_PATH=/caminho/para/arquivo.csv jupyter notebook
```

## Esquema esperado

O carregador (`src/data.py`) aceita nomes de colunas com qualquer combinação de maiúsculas e minúsculas e exige pelo menos:

| Coluna | Conteúdo |
|---|---|
| `Method` | Método HTTP (GET, POST, PUT) |
| `URL` | URL requisitada |
| `content` | Corpo da requisição (vazio em GETs) |
| `classification` | 0 = normal, 1 = anômala |

A versão comum do CSV tem 61.065 linhas e 17 colunas.
