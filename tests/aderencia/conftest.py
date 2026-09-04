"""Coletor de resultados: grava o JSON da bateria mesmo quando os testes passam.

Os testes registram cada série em `_COLETA` (via fixture `coletor`) ANTES de
asseverar, de modo que uma asserção que falha não impede o registro. Ao fim da
sessão, escreve resultados/pytest_aderencia_<data>.json.
"""
import json
from datetime import datetime
from pathlib import Path

import pytest

_COLETA = {}


@pytest.fixture(scope="session")
def coletor():
    return _COLETA


def pytest_sessionfinish(session, exitstatus):
    if not _COLETA:
        return
    out = Path(__file__).resolve().parents[2] / "resultados"
    out.mkdir(exist_ok=True)
    destino = out / f"pytest_aderencia_{datetime.now():%Y%m%d}.json"
    with open(destino, "w") as f:
        json.dump(_COLETA, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n[conftest] resultados gravados em {destino}")
