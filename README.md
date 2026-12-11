# Detecção de Ataques em Aplicações Web com Machine Learning

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-EB5B25)
![AppSec](https://img.shields.io/badge/AppSec-OWASP-000000?logo=owasp&logoColor=white)

**Trabalho de Conclusão de Curso — Ciência da Computação · Universidade Paulista (UNIP), 2025**  
**Título original:** *Análise de Vulnerabilidades em Aplicações Web*  

Classificação de requisições HTTP como **normais** ou **maliciosas** a partir do conteúdo da requisição, comparando cinco algoritmos de aprendizado de máquina no dataset **CSIC 2010** (61.065 requisições).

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

## Tecnologias

Python 3.11 · pandas · NumPy · scikit-learn · XGBoost · NLTK · Matplotlib · Seaborn · Jupyter Notebook · Ubuntu 22.04

## Competências aplicadas

- **Segurança de aplicações web:** análise de requisições HTTP e de vetores de ataque (SQLi, XSS, injeções)
- **Machine Learning:** classificação supervisionada, comparação de modelos, validação cruzada e ajuste de hiperparâmetros
- **Processamento de texto:** TF-IDF, tokenização e stemming aplicados a tráfego HTTP
- **Avaliação de modelos:** escolha de métricas adequadas a um problema de segurança (recall vs. precisão, AUC-ROC, matriz de confusão)

## Sobre este repositório

Esta é a documentação técnica do TCC. Os números acima são os registrados no trabalho original. O código-fonte do experimento não faz parte desta publicação, e o dataset deve ser obtido na fonte oficial, respeitando suas condições de uso. Veja o [Escopo](docs/ESCOPO.md).

**Próximo passo:** publicar uma reimplementação reprodutível do pipeline em Jupyter Notebook.

## Estrutura

```text
README.md
docs/
  METODOLOGIA.md   # Dados, pré-processamento, modelagem e ambiente
  RESULTADOS.md    # Métricas por modelo, interpretação e ressalvas
  ESCOPO.md        # O que esta publicação inclui
```

## Autoria

**Gabriel Mani Ananias** e **Eloisa Vitória Rodrigues**  
Orientação: **Prof. João Otávio Gonçalves Calis**  
Universidade Paulista (UNIP)
