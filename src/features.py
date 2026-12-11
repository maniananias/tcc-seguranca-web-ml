"""Pré-processamento e atributos manuais de requisições HTTP.

As funções aqui são puras (sem estado) para poderem ser testadas
isoladamente em ``tests/test_features.py``.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from urllib.parse import unquote_plus

# Padrões de ataque usados como atributos binários (indicadores).
SQL_PATTERN = re.compile(
    r"\b(select|union|insert|update|delete|drop|from|where|exec|sleep|benchmark)\b"
    r"|\bor\b\s*['\"]?\d+['\"]?\s*=\s*['\"]?\d+"
    r"|--|/\*|;\s*$",
    re.IGNORECASE,
)
XSS_PATTERN = re.compile(
    r"<\s*script|javascript:|on(error|load|mouseover|click)\s*=|alert\s*\(|<\s*img|<\s*iframe",
    re.IGNORECASE,
)
TRAVERSAL_PATTERN = re.compile(r"\.\./|\.\.\\|/etc/passwd|boot\.ini|\.bak\b|\.old\b|~$", re.IGNORECASE)
CRLF_PATTERN = re.compile(r"[\r\n]|%0d|%0a", re.IGNORECASE)
SSI_PATTERN = re.compile(r"<!--\s*#\s*(exec|include|echo)", re.IGNORECASE)

SPECIAL_CHARS = set("'\"<>();=&%*/\\|`$!{}[]")

NUMERIC_FEATURES = [
    "url_len",
    "content_len",
    "n_params",
    "n_special",
    "special_ratio",
    "digit_ratio",
    "upper_ratio",
    "entropy",
    "has_sql",
    "has_xss",
    "has_traversal",
    "has_crlf",
    "has_ssi",
    "is_post",
]


def decode(text: object, rounds: int = 2) -> str:
    """Decodifica URL-encoding (inclusive duplo) e devolve texto em minúsculas.

    Atacantes costumam codificar o payload (ex.: ``%27%20OR%201%3D1``) para
    escapar de filtros simples; decodificar expõe o padrão real.
    Valores ausentes (NaN/None) viram string vazia.
    """
    if text is None or (isinstance(text, float) and math.isnan(text)):
        return ""
    s = str(text)
    for _ in range(rounds):
        decoded = unquote_plus(s, errors="replace")
        if decoded == s:
            break
        s = decoded
    return s


def shannon_entropy(s: str) -> float:
    """Entropia de Shannon (bits por caractere). Payloads ofuscados tendem a ter entropia maior."""
    if not s:
        return 0.0
    counts = Counter(s)
    n = len(s)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def strip_http_version(url: str) -> str:
    """Remove o sufixo ' HTTP/1.1' que aparece na coluna URL do CSV do CSIC 2010."""
    return re.sub(r"\s+HTTP/\d(\.\d)?\s*$", "", url, flags=re.IGNORECASE)


def build_request_text(method: object, url: object, content: object) -> str:
    """Junta método, URL e corpo decodificados em um único texto, base do TF-IDF."""
    u = strip_http_version(decode(url))
    c = decode(content)
    m = "" if method is None or (isinstance(method, float) and math.isnan(method)) else str(method)
    return f"{m} {u} {c}".strip().lower()


def extract_features(method: object, url: object, content: object) -> dict[str, float]:
    """Calcula atributos numéricos interpretáveis de uma requisição.

    Complementam o TF-IDF com sinais que um analista de segurança
    reconheceria: tamanho, caracteres especiais e assinaturas de ataque.
    """
    u = strip_http_version(decode(url))
    c = decode(content)
    raw = f"{u} {c}"
    n = max(len(raw), 1)

    query = u.split("?", 1)[1] if "?" in u else ""
    params = [p for p in (query + "&" + c).split("&") if "=" in p]

    return {
        "url_len": float(len(u)),
        "content_len": float(len(c)),
        "n_params": float(len(params)),
        "n_special": float(sum(ch in SPECIAL_CHARS for ch in raw)),
        "special_ratio": sum(ch in SPECIAL_CHARS for ch in raw) / n,
        "digit_ratio": sum(ch.isdigit() for ch in raw) / n,
        "upper_ratio": sum(ch.isupper() for ch in raw) / n,
        "entropy": shannon_entropy(raw),
        "has_sql": float(bool(SQL_PATTERN.search(raw))),
        "has_xss": float(bool(XSS_PATTERN.search(raw))),
        "has_traversal": float(bool(TRAVERSAL_PATTERN.search(raw))),
        "has_crlf": float(bool(CRLF_PATTERN.search(raw))),
        "has_ssi": float(bool(SSI_PATTERN.search(raw))),
        "is_post": float(str(method).strip().upper() == "POST"),
    }
