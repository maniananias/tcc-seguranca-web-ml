# Detecção de Ataques em Aplicações Web com Machine Learning

[![Testes](https://github.com/maniananias/tcc-seguranca-web-ml/actions/workflows/tests.yml/badge.svg)](https://github.com/maniananias/tcc-seguranca-web-ml/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-EB5B25)
![AppSec](https://img.shields.io/badge/AppSec-OWASP-000000?logo=owasp&logoColor=white)

**Trabalho de Conclusão de Curso — Ciência da Computação · Universidade Paulista (UNIP), 2025**  
**Título original:** *Análise de Vulnerabilidades em Aplicações Web*  

Classificação de requisições HTTP como **normais** ou **maliciosas** a partir do conteúdo da requisição, comparando algoritmos de aprendizado de máquina no dataset **CSIC 2010** (61.065 requisições).

O repositório reúne **(1)** a documentação e os resultados do TCC e **(2)** uma [reimplementação reprodutível do pipeline](notebooks/01_pipeline_deteccao_ataques.ipynb), com código modular e testes automatizados.

## Em resumo

| | |
|---|---|
| **Problema** | Identificar requisições HTTP de ataque (como SQL Injection e XSS) antes que cheguem à aplicação |
| **Dados** | HTTP Dataset CSIC 2010 · 61.065 requisições · ~41% anômalas |
| **Abordagem** | Pré-processamento textual (tokenização, stemming, TF-IDF), engenharia de atributos, PCA e comparação de 5 classificadores |
| **Melhor modelo** | **Gradient Boosting**: F1-score 0,926 · acurácia 94% · AUC-ROC 0,988 |
| **Maior recall de ataques** | **XGBoost**: detectou 95% das requisições maliciosas do conjunto de teste |

## Por que isso importa

Ferramentas como **WAF** (Web Application Firewall) e **IDS** tradicionais dependem de regras e assinaturas escritas manualmente, que deixam passar variações de ataques conhecidos. Um modelo treinado com exemplos reais aprende os padrões das requisições maliciosas e pode complementar essas regras.

O CSIC 2010 simula o tráfego de uma loja virtual e inclui ataques como **SQL Injection, XSS, CRLF Injection, Buffer Overflow, Server Side Include, Parameter Tampering e vazamento de arquivos**, categorias presentes no OWASP Top 10.

## Pipeline

```mermaid
flowchart LR
    A[Requisições HTTP<br/>CSIC 2010] --> B[Limpeza e<br/>preparação]
    B --> C[Tokenização,<br/>stemming e TF-IDF]
    C --> D[Engenharia de atributos<br/>URL + conteúdo]
    D --> E[Redução de<br/>dimensionalidade PCA]
    E --> F[5 classificadores<br/>+ validação cruzada]
    F --> G[Recall · F1 ·<br/>AUC-ROC · Acurácia]
```

- **Divisão:** 80% treino / 20% teste, com validação cruzada e busca de hiperparâmetros
- **Atributos:** 57 no total (20 de URL, 30 de conteúdo e 7 derivados)
- **Métrica priorizada:** recall da classe maliciosa, porque um ataque não detectado (falso negativo) custa mais que um alarme falso

Detalhes em [Metodologia](docs/METODOLOGIA.md).

## Resultados

| Modelo | F1-score (validação cruzada) | Acurácia (teste) | Recall de ataques |
|---|---:|---:|---:|
| **Gradient Boosting** | **0,9257** ± 0,0057 | **0,94** | 0,90 |
| XGBoost | 0,9195 ± 0,0091 | 0,93 | **0,95** |
| Random Forest | 0,9074 ± 0,0045 | 0,92 | 0,94 |
| Logistic Regression | 0,7839 ± 0,0109 | 0,83 | — |
| Naive Bayes | 0,4720 ± 0,0126 | 0,68 | — |

**Principais conclusões:**

- Modelos de *ensemble* baseados em árvores (Gradient Boosting, XGBoost, Random Forest) superaram com folga os modelos lineares e probabilísticos.
- **Gradient Boosting** teve o melhor equilíbrio geral (maior F1 e AUC-ROC de 0,988).
- **XGBoost** é a escolha mais indicada quando o objetivo é deixar passar o menor número possível de ataques.
- O Naive Bayes teve desempenho fraco, provavelmente porque a suposição de independência entre atributos do modelo não se sustenta em requisições HTTP.

Discussão completa e ressalvas em [Resultados](docs/RESULTADOS.md).

## Reimplementação reprodutível (2026)

O [notebook](notebooks/01_pipeline_deteccao_ataques.ipynb) refaz o experimento do zero, com algumas melhorias de metodologia em relação ao trabalho original:

| Etapa | Como foi feito | Por quê |
|---|---|---|
| Decodificação | URL-decoding duplo antes de qualquer análise | Expõe payloads ofuscados (`%27%20OR%201%3D1` → `' OR 1=1`) |
| Vazamento de alvo | Coluna `Unnamed: 0` descartada | Ela contém o rótulo em texto e inflaria os resultados |
| Duplicatas | Removidas antes da divisão treino/teste | Requisições repetidas nos dois conjuntos tornam as métricas otimistas |
| Representação | TF-IDF de n-gramas de caracteres (2–4) + TruncatedSVD | Captura fragmentos de ataque mesmo dentro de palavras |
| Atributos manuais | 14 atributos: tamanhos, entropia e indicadores de SQLi, XSS, path traversal, CRLF e SSI | Sinais interpretáveis que um analista de segurança reconheceria |
| Validação | 5 folds estratificados, pré-processamento ajustado só no treino de cada fold | Evita vazamento entre treino e validação |
| Análise de erros | Lista de ataques não detectados (falsos negativos) | Mostra onde o modelo falha |

Modelos comparados: Gradient Boosting, XGBoost, Random Forest, Logistic Regression, SVM linear e Naive Bayes.

As funções de pré-processamento ficam em [`src/`](src) e são cobertas por **27 testes automatizados** (pytest), executados no GitHub Actions a cada push.

> **Resultados da reimplementação:** pendentes da execução na base completa. As métricas desta seção serão publicadas em `results/` e comparadas com as do TCC.

### Como executar

```bash
git clone https://github.com/maniananias/tcc-seguranca-web-ml.git
cd tcc-seguranca-web-ml
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Baixe o dataset conforme data/README.md e salve em data/csic_database.csv
pytest                      # testes das funções de pré-processamento
jupyter notebook notebooks/01_pipeline_deteccao_ataques.ipynb
```

Na base completa, a execução leva alguns minutos em um notebook comum; o Gradient Boosting é a etapa mais lenta.

## Tecnologias

Python 3.11 · pandas · NumPy · scikit-learn · XGBoost · NLTK · Matplotlib · Seaborn · Jupyter Notebook · pytest · GitHub Actions

## Competências aplicadas

- **Segurança de aplicações web:** análise de requisições HTTP e de vetores de ataque (SQLi, XSS, injeções)
- **Machine Learning:** classificação supervisionada, comparação de modelos, validação cruzada e ajuste de hiperparâmetros
- **Processamento de texto:** TF-IDF, tokenização e stemming aplicados a tráfego HTTP
- **Avaliação de modelos:** escolha de métricas adequadas a um problema de segurança (recall vs. precisão, AUC-ROC, matriz de confusão)
- **Qualidade de software:** código modular, testes automatizados e integração contínua

## Sobre este repositório

As métricas das seções *Em resumo* e *Resultados* são as registradas no TCC. O código original do experimento não foi publicado; o código deste repositório é a reimplementação descrita acima. O dataset não é versionado e deve ser obtido na fonte, respeitando suas condições de uso. Veja o [Escopo](docs/ESCOPO.md).

## Estrutura

```text
├── notebooks/
│   └── 01_pipeline_deteccao_ataques.ipynb   # Reimplementação do pipeline
├── src/
│   ├── features.py    # Decodificação, texto da requisição e atributos manuais
│   └── data.py        # Carga, validação do esquema e remoção de duplicatas
├── tests/
│   └── test_features.py                     # 27 testes (pytest)
├── data/README.md     # Como obter o dataset
├── results/           # Métricas geradas pelo notebook (CSV)
├── figures/           # Gráficos gerados pelo notebook
├── docs/
│   ├── METODOLOGIA.md # Metodologia do TCC
│   ├── RESULTADOS.md  # Resultados do TCC, interpretação e ressalvas
│   └── ESCOPO.md      # O que esta publicação inclui
├── requirements.txt
└── .github/workflows/tests.yml              # CI
```

## Autoria

**Gabriel Mani Ananias** e **Eloisa Vitória Rodrigues**  
Orientação: **Prof. João Otávio Gonçalves Calis**  
Universidade Paulista (UNIP)
