"""Testes unitários das regras de limpeza e qualidade de dados (Pandas ETL)."""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from gerar_dados_sujos import gerar_csv_sujo  # noqa: E402
from tratar_dados import tratar_dataframe  # noqa: E402


def test_gerar_csv_sujo_dimensoes_e_colunas():
    df = gerar_csv_sujo(n_linhas=30)
    assert len(df) == 30
    assert list(df.columns) == ["nome", "idade", "email", "cidade", "salario"]


def test_tratar_dataframe_regras_qualidade():
    bruto = pd.DataFrame(
        [
            {"nome": "  Ana Silva  ", "idade": 30, "email": "ANA@TESTE.COM", "cidade": "  ", "salario": 4500.0},
            {"nome": "Bruno Costa", "idade": None, "email": "Bruno@Mail.org", "cidade": "Recife", "salario": 6200.0},
            {"nome": "Carla Nula", "idade": 50, "email": "c@mail.com", "cidade": None, "salario": -1.0},
            {"nome": "Diego Sem Salario", "idade": 40, "email": "d@mail.com", "cidade": "", "salario": None},
        ]
    )
    limpo, antes, depois, removidas = tratar_dataframe(bruto)
    assert antes == 4
    assert depois == 2
    assert removidas == 2
    assert list(limpo["nome"]) == ["Ana Silva", "Bruno Costa"]
    assert list(limpo["email"]) == ["ana@teste.com", "bruno@mail.org"]
    assert list(limpo["cidade"]) == ["Não informado", "Recife"]
    assert limpo["idade"].isna().sum() == 0
    assert (limpo["salario"] > 0).all()
