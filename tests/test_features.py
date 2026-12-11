import math

import pandas as pd
import pytest

from src.data import deduplicate, prepare
from src.features import (
    NUMERIC_FEATURES,
    build_request_text,
    decode,
    extract_features,
    shannon_entropy,
    strip_http_version,
)


class TestDecode:
    def test_decodifica_url_encoding(self):
        assert decode("id%3D1%27%20OR%201%3D1") == "id=1' OR 1=1"

    def test_decodifica_codificacao_dupla(self):
        assert decode("%253Cscript%253E") == "<script>"

    def test_mais_vira_espaco(self):
        assert decode("nome=Jo%C3%A3o+Silva") == "nome=João Silva"

    @pytest.mark.parametrize("valor", [None, float("nan")])
    def test_valores_ausentes_viram_vazio(self, valor):
        assert decode(valor) == ""


class TestUtilitarios:
    def test_remove_versao_http(self):
        assert strip_http_version("http://localhost:8080/index.jsp HTTP/1.1") == "http://localhost:8080/index.jsp"

    def test_entropia_texto_vazio(self):
        assert shannon_entropy("") == 0.0

    def test_entropia_de_caractere_unico_e_zero(self):
        assert shannon_entropy("aaaa") == 0.0

    def test_entropia_de_dois_simbolos_equilibrados(self):
        assert math.isclose(shannon_entropy("abab"), 1.0)

    def test_texto_da_requisicao_junta_metodo_url_e_corpo(self):
        txt = build_request_text("POST", "/login.jsp HTTP/1.1", "user=ADMIN&pass=x%27")
        assert txt == "post /login.jsp user=admin&pass=x'"


class TestAssinaturasDeAtaque:
    @pytest.mark.parametrize(
        "payload",
        ["id=1' or 1=1", "id=1 UNION SELECT password FROM users", "x=1;--", "q=1/*comentario*/"],
    )
    def test_detecta_sql_injection(self, payload):
        assert extract_features("GET", f"/p.jsp?{payload}", "")["has_sql"] == 1.0

    @pytest.mark.parametrize(
        "payload",
        ["<script>alert(1)</script>", "<img src=x onerror=alert(1)>", "javascript:alert(1)"],
    )
    def test_detecta_xss(self, payload):
        assert extract_features("GET", "/p.jsp", f"q={payload}")["has_xss"] == 1.0

    def test_detecta_path_traversal(self):
        assert extract_features("GET", "/../../etc/passwd", "")["has_traversal"] == 1.0

    def test_detecta_crlf_codificado(self):
        assert extract_features("GET", "/p.jsp?x=a%0d%0aSet-Cookie:x", "")["has_crlf"] == 1.0

    def test_detecta_ssi(self):
        assert extract_features("POST", "/p.jsp", 'x=<!--#exec cmd="ls"-->')["has_ssi"] == 1.0

    def test_requisicao_normal_nao_dispara_indicadores(self):
        f = extract_features("GET", "/tienda1/publico/anadir.jsp?id=3&nombre=Vino+Rioja&precio=100", "")
        for key in ["has_sql", "has_xss", "has_traversal", "has_crlf", "has_ssi"]:
            assert f[key] == 0.0, key


class TestAtributosNumericos:
    def test_retorna_todas_as_colunas_esperadas(self):
        assert list(extract_features("GET", "/", "")) == NUMERIC_FEATURES

    def test_conta_parametros_da_query_e_do_corpo(self):
        f = extract_features("POST", "/a.jsp?x=1&y=2", "z=3")
        assert f["n_params"] == 3.0
        assert f["is_post"] == 1.0

    def test_razoes_ficam_entre_0_e_1(self):
        f = extract_features("GET", "/A1'<>", "B2")
        for key in ["special_ratio", "digit_ratio", "upper_ratio"]:
            assert 0.0 <= f[key] <= 1.0


class TestPreparacaoDoDataset:
    @pytest.fixture
    def df(self):
        return pd.DataFrame(
            {
                "method": ["GET", "GET", "GET", "POST"],
                "url": ["/a.jsp?id=1", "/a.jsp?id=1", "/b.jsp", "/c.jsp"],
                "content": [None, None, None, "x=' or 1=1"],
                "classification": [0, 0, 0, 1],
            }
        )

    def test_prepare_gera_texto_atributos_e_rotulo(self, df):
        out = prepare(df)
        assert list(out.columns) == ["request_text", *NUMERIC_FEATURES, "label"]
        assert out["label"].tolist() == [0, 0, 0, 1]

    def test_deduplicate_remove_repetidas(self, df):
        out, stats = deduplicate(prepare(df))
        assert len(out) == 3
        assert stats["linhas_removidas"] == 1

    def test_deduplicate_remove_rotulos_conflitantes(self):
        df = pd.DataFrame(
            {"method": ["GET", "GET", "GET"], "url": ["/a", "/a", "/b"],
             "content": [None, None, None], "classification": [0, 1, 0]}
        )
        out, stats = deduplicate(prepare(df))
        assert stats["textos_com_rotulo_conflitante"] == 1
        assert out["request_text"].tolist() == ["get /b"]
