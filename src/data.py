"""Carga e preparação do HTTP Dataset CSIC 2010 (versão CSV)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .features import NUMERIC_FEATURES, build_request_text, extract_features

REQUIRED = ["method", "url", "content", "classification"]

# Colunas descartadas e motivo. Ficam documentadas porque são decisões
# que afetam diretamente a validade dos resultados.
DROPPED_COLUMNS = {
    "unnamed: 0": "contém o rótulo em texto (Normal/Anomalous) — vazamento de alvo",
    "cookie": "ID de sessão gerado pelo servidor, não descreve o ataque",
    "lenght": "redundante com content_len (e grafado errado no CSV original)",
}


def load_csic(path: str | Path) -> pd.DataFrame:
    """Lê o CSV, padroniza nomes de colunas e valida o esquema mínimo."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset não encontrado em '{path}'. Veja data/README.md para baixar o CSIC 2010."
        )
    df = pd.read_csv(path, low_memory=False)
    df.columns = [c.strip().lower() for c in df.columns]

    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}. Colunas lidas: {list(df.columns)}")

    df["classification"] = pd.to_numeric(df["classification"], errors="raise").astype(int)
    if not set(df["classification"].unique()) <= {0, 1}:
        raise ValueError("A coluna 'classification' deve conter apenas 0 (normal) e 1 (anômala).")
    return df


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Gera o texto da requisição e os atributos numéricos.

    Retorna um DataFrame com ``request_text``, as colunas de
    ``NUMERIC_FEATURES`` e o alvo ``label``.
    """
    texts = [
        build_request_text(m, u, c) for m, u, c in zip(df["method"], df["url"], df["content"])
    ]
    feats = pd.DataFrame(
        [extract_features(m, u, c) for m, u, c in zip(df["method"], df["url"], df["content"])],
        index=df.index,
    )
    out = pd.concat([pd.Series(texts, index=df.index, name="request_text"), feats], axis=1)
    out["label"] = df["classification"].to_numpy()
    return out[["request_text", *NUMERIC_FEATURES, "label"]]


def deduplicate(data: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Remove requisições repetidas e conflitos de rótulo.

    Requisições idênticas em treino e teste inflam as métricas, porque o
    modelo "decora" exemplos em vez de generalizar. Textos idênticos com
    rótulos diferentes são ambíguos e também são removidos.
    """
    before = len(data)
    labels_per_text = data.groupby("request_text")["label"].nunique()
    conflicting = labels_per_text[labels_per_text > 1].index
    no_conflict = data[~data["request_text"].isin(conflicting)]
    deduped = no_conflict.drop_duplicates(subset="request_text").reset_index(drop=True)
    stats = {
        "linhas_originais": before,
        "textos_com_rotulo_conflitante": int(len(conflicting)),
        "linhas_removidas": before - len(deduped),
        "linhas_finais": len(deduped),
    }
    return deduped, stats
