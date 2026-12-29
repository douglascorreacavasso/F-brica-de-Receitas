# -*- coding: utf-8 -*-
"""Caso dourado (PLANO-MELHORIAS-2026-12-21): congela a SAÍDA de cada modo para as entradas de aula de cenario().
Se uma mudança alterar qualquer saída sem querer, este teste avisa qual modo/variante mudou.
Mudou de propósito? Regere:  set DOURADO_REGERAR=1 && python -m pytest tests/test_dourado.py  (e suba o JSON novo).
"""
import hashlib, json, os
import pytest
from desktop_core import MODOS, cenario, processar

ARQ = os.path.join(os.path.dirname(__file__), "dourado", "receitas_v1.json")
VERSAO_PAYLOAD = 1


def _canon(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def _casos():
    out = {}
    for m in MODOS:
        base = cenario(m)[0]
        for v in (0, 1, 2):
            try:
                d, _ = cenario(m, v)
            except Exception:
                continue
            if v and d == base:
                continue
            out[f"{m}/{v}"] = hashlib.sha256(_canon(processar(m, d)).encode("utf-8")).hexdigest()
    return out


def test_saida_igual_ao_dourado():
    atual = _casos()
    if os.environ.get("DOURADO_REGERAR") == "1" or not os.path.exists(ARQ):
        os.makedirs(os.path.dirname(ARQ), exist_ok=True)
        with open(ARQ, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"versao_payload": VERSAO_PAYLOAD, "casos": atual}, f, ensure_ascii=False, indent=1, sort_keys=True)
        pytest.skip("dourado (re)gerado")
    with open(ARQ, encoding="utf-8") as f:
        dourado = json.load(f)
    assert dourado["versao_payload"] == VERSAO_PAYLOAD, "formato do dourado mudou: regere de propósito"
    mudou = sorted(k for k in set(dourado["casos"]) | set(atual) if dourado["casos"].get(k) != atual.get(k))
    assert not mudou, f"saída mudou em: {mudou}"
