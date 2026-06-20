from pathlib import Path

import pandas as pd
import pytest

from src.algoritmo_genetico_rotas import (
    ConfigAG,
    avaliar_rota,
    carregar_pontos,
    cruzamento_ordenado,
    executar_algoritmo_genetico,
    mutacao_por_troca,
    validar_pontos,
)


RAIZ = Path(__file__).resolve().parents[1]
CAMINHO_DADOS = RAIZ / 'data' / 'pontos_entrega.csv'


def test_carregar_pontos_valida_dados_obrigatorios() -> None:
    pontos = carregar_pontos(CAMINHO_DADOS)

    assert len(pontos) == 14
    assert set(pontos.columns) == {'id', 'nome', 'x_km', 'y_km', 'prioridade'}
    assert not pontos.isna().any().any()
    assert pontos['prioridade'].between(1, 5).all()


def test_validar_pontos_rejeita_valores_nulos() -> None:
    pontos = pd.DataFrame(
        {
            'id': ['E01'],
            'nome': [None],
            'x_km': [1.0],
            'y_km': [2.0],
            'prioridade': [5],
        }
    )

    with pytest.raises(ValueError, match='valores nulos'):
        validar_pontos(pontos)


def test_cruzamento_ordenado_mantem_permutacao_valida() -> None:
    pai_a = ['A', 'B', 'C', 'D', 'E', 'F']
    pai_b = ['F', 'E', 'D', 'C', 'B', 'A']
    rng = __import__('random').Random(7)

    filho = cruzamento_ordenado(pai_a, pai_b, rng)

    assert len(filho) == len(pai_a)
    assert set(filho) == set(pai_a)


def test_mutacao_por_troca_mantem_mesmos_genes() -> None:
    individuo = ['A', 'B', 'C', 'D']
    rng = __import__('random').Random(3)

    mutante = mutacao_por_troca(individuo, taxa_mutacao=1.0, rng=rng)

    assert set(mutante) == set(individuo)
    assert len(mutante) == len(individuo)


def test_algoritmo_gera_rota_valida_e_melhora_referencia_aleatoria() -> None:
    pontos = carregar_pontos(CAMINHO_DADOS)
    config = ConfigAG(tamanho_populacao=70, geracoes=90, elite=3, semente=11)
    resultado = executar_algoritmo_genetico(pontos, config)

    ids_entrega = set(pontos['id'])
    rota_referencia = tuple(reversed(tuple(pontos['id'])))
    avaliacao_referencia = avaliar_rota(
        rota_referencia,
        pontos,
        peso_prioridade=config.peso_prioridade,
    )

    assert set(resultado.melhor_rota) == ids_entrega
    assert len(resultado.melhor_rota) == len(ids_entrega)
    assert resultado.avaliacao.custo_total < avaliacao_referencia.custo_total
    assert resultado.historico['melhor_custo'].iloc[-1] <= resultado.historico['melhor_custo'].iloc[0]
