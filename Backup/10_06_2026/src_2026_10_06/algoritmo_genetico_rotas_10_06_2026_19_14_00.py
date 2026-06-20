from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Iterable, Sequence

import pandas as pd

try:
    import plotly.graph_objects as go
except ImportError:  # pragma: no cover - caminho usado apenas sem dependencia opcional
    go = None


BASE = {
    'id': 'BASE',
    'nome': 'Base Logistica',
    'x_km': 0.0,
    'y_km': 0.0,
}


@dataclass(frozen=True)
class ConfigAG:
    tamanho_populacao: int = 120
    geracoes: int = 250
    taxa_crossover: float = 0.88
    taxa_mutacao: float = 0.22
    elite: int = 4
    peso_prioridade: float = 3.5
    semente: int = 42


@dataclass(frozen=True)
class AvaliacaoRota:
    custo_total: float
    distancia_km: float
    penalidade_prioridade: float


@dataclass(frozen=True)
class ResultadoAG:
    melhor_rota: tuple[str, ...]
    avaliacao: AvaliacaoRota
    historico: pd.DataFrame
    config: ConfigAG


def caminho_raiz_projeto() -> Path:
    return Path(__file__).resolve().parents[1]


def carregar_pontos(caminho_csv: str | Path) -> pd.DataFrame:
    caminho = Path(caminho_csv)
    if not caminho.exists():
        raise FileNotFoundError(f'Arquivo de pontos nao encontrado: {caminho}')

    pontos = pd.read_csv(caminho)
    validar_pontos(pontos)

    pontos = pontos.copy()
    pontos['id'] = pontos['id'].astype(str)
    pontos['nome'] = pontos['nome'].astype(str)
    pontos['x_km'] = pontos['x_km'].astype(float)
    pontos['y_km'] = pontos['y_km'].astype(float)
    pontos['prioridade'] = pontos['prioridade'].astype(int)
    return pontos


def validar_pontos(pontos: pd.DataFrame) -> None:
    colunas_obrigatorias = {'id', 'nome', 'x_km', 'y_km', 'prioridade'}
    colunas_faltantes = colunas_obrigatorias.difference(pontos.columns)
    if colunas_faltantes:
        raise ValueError(
            'Colunas obrigatorias ausentes: '
            + ', '.join(sorted(colunas_faltantes))
        )

    if pontos.empty:
        raise ValueError('A base de entregas esta vazia.')

    if pontos[list(colunas_obrigatorias)].isna().any().any():
        raise ValueError('A base de entregas contem valores nulos.')

    if pontos['id'].astype(str).duplicated().any():
        duplicados = pontos.loc[pontos['id'].astype(str).duplicated(), 'id'].tolist()
        raise ValueError(f'IDs de entrega duplicados: {duplicados}')

    for coluna in ['x_km', 'y_km', 'prioridade']:
        valores_convertidos = pd.to_numeric(pontos[coluna], errors='coerce')
        if valores_convertidos.isna().any():
            raise ValueError(f'A coluna {coluna} contem valores nao numericos.')

    prioridades = pd.to_numeric(pontos['prioridade'])
    if not prioridades.between(1, 5).all():
        raise ValueError('A prioridade precisa estar entre 1 e 5.')


def distancia_euclidiana(origem: tuple[float, float], destino: tuple[float, float]) -> float:
    return math.dist(origem, destino)


def mapa_pontos(pontos: pd.DataFrame) -> dict[str, dict[str, float | int | str]]:
    return {
        str(linha.id): {
            'id': str(linha.id),
            'nome': str(linha.nome),
            'x_km': float(linha.x_km),
            'y_km': float(linha.y_km),
            'prioridade': int(linha.prioridade),
        }
        for linha in pontos.itertuples(index=False)
    }


def validar_rota(rota: Sequence[str], pontos: pd.DataFrame) -> None:
    ids_esperados = set(pontos['id'].astype(str))
    ids_rota = set(rota)

    if len(rota) != len(ids_esperados):
        raise ValueError('A rota precisa visitar cada entrega exatamente uma vez.')

    if ids_rota != ids_esperados:
        faltantes = sorted(ids_esperados.difference(ids_rota))
        extras = sorted(ids_rota.difference(ids_esperados))
        raise ValueError(f'Rota invalida. Faltantes: {faltantes}. Extras: {extras}.')


def calcular_distancia_rota(rota: Sequence[str], pontos: pd.DataFrame) -> float:
    validar_rota(rota, pontos)
    entregas = mapa_pontos(pontos)
    ponto_atual = (float(BASE['x_km']), float(BASE['y_km']))
    distancia_total = 0.0

    for entrega_id in rota:
        entrega = entregas[entrega_id]
        proximo_ponto = (float(entrega['x_km']), float(entrega['y_km']))
        distancia_total += distancia_euclidiana(ponto_atual, proximo_ponto)
        ponto_atual = proximo_ponto

    distancia_total += distancia_euclidiana(
        ponto_atual,
        (float(BASE['x_km']), float(BASE['y_km'])),
    )
    return distancia_total


def calcular_penalidade_prioridade(rota: Sequence[str], pontos: pd.DataFrame) -> float:
    validar_rota(rota, pontos)
    entregas = mapa_pontos(pontos)
    total_entregas = len(rota)
    if total_entregas == 1:
        return 0.0

    penalidade = 0.0
    for posicao, entrega_id in enumerate(rota, start=1):
        atraso_relativo = (posicao - 1) / (total_entregas - 1)
        prioridade = int(entregas[entrega_id]['prioridade'])
        penalidade += prioridade * atraso_relativo

    return penalidade


def avaliar_rota(
    rota: Sequence[str],
    pontos: pd.DataFrame,
    peso_prioridade: float = 3.5,
) -> AvaliacaoRota:
    distancia = calcular_distancia_rota(rota, pontos)
    penalidade = calcular_penalidade_prioridade(rota, pontos)
    custo = distancia + peso_prioridade * penalidade
    return AvaliacaoRota(
        custo_total=custo,
        distancia_km=distancia,
        penalidade_prioridade=penalidade,
    )


def criar_individuo(ids_entrega: Sequence[str], rng: random.Random) -> list[str]:
    individuo = list(ids_entrega)
    rng.shuffle(individuo)
    return individuo


def inicializar_populacao(
    ids_entrega: Sequence[str],
    tamanho_populacao: int,
    rng: random.Random,
) -> list[list[str]]:
    return [criar_individuo(ids_entrega, rng) for _ in range(tamanho_populacao)]


def selecionar_por_roleta(
    populacao: Sequence[Sequence[str]],
    avaliacoes: Sequence[AvaliacaoRota],
    rng: random.Random,
) -> list[str]:
    aptidoes = [1 / (1 + avaliacao.custo_total) for avaliacao in avaliacoes]
    soma_aptidoes = sum(aptidoes)
    alvo = rng.uniform(0, soma_aptidoes)
    acumulado = 0.0

    for individuo, aptidao in zip(populacao, aptidoes):
        acumulado += aptidao
        if acumulado >= alvo:
            return list(individuo)

    return list(populacao[-1])


def cruzamento_ordenado(
    pai_a: Sequence[str],
    pai_b: Sequence[str],
    rng: random.Random,
) -> list[str]:
    tamanho = len(pai_a)
    inicio, fim = sorted(rng.sample(range(tamanho), 2))
    fim += 1

    filho: list[str | None] = [None] * tamanho
    filho[inicio:fim] = pai_a[inicio:fim]

    genes_pai_b = [gene for gene in pai_b if gene not in filho]
    posicoes_livres = list(range(fim, tamanho)) + list(range(0, inicio))

    for posicao, gene in zip(posicoes_livres, genes_pai_b):
        filho[posicao] = gene

    return [gene for gene in filho if gene is not None]


def mutacao_por_troca(
    individuo: Sequence[str],
    taxa_mutacao: float,
    rng: random.Random,
) -> list[str]:
    mutante = list(individuo)
    if rng.random() < taxa_mutacao:
        posicao_a, posicao_b = rng.sample(range(len(mutante)), 2)
        mutante[posicao_a], mutante[posicao_b] = mutante[posicao_b], mutante[posicao_a]
    return mutante


def registrar_historico(
    geracao: int,
    populacao: Sequence[Sequence[str]],
    avaliacoes: Sequence[AvaliacaoRota],
) -> dict[str, float | int]:
    melhor_indice = min(range(len(avaliacoes)), key=lambda indice: avaliacoes[indice].custo_total)
    melhor = avaliacoes[melhor_indice]
    return {
        'geracao': geracao,
        'melhor_custo': melhor.custo_total,
        'custo_medio': mean(avaliacao.custo_total for avaliacao in avaliacoes),
        'distancia_melhor_km': melhor.distancia_km,
        'penalidade_melhor': melhor.penalidade_prioridade,
    }


def executar_algoritmo_genetico(
    pontos: pd.DataFrame,
    config: ConfigAG | None = None,
) -> ResultadoAG:
    config = config or ConfigAG()
    rng = random.Random(config.semente)
    ids_entrega = tuple(pontos['id'].astype(str))
    populacao = inicializar_populacao(ids_entrega, config.tamanho_populacao, rng)
    historico = []

    for geracao in range(config.geracoes + 1):
        avaliacoes = [
            avaliar_rota(individuo, pontos, config.peso_prioridade)
            for individuo in populacao
        ]
        historico.append(registrar_historico(geracao, populacao, avaliacoes))

        if geracao == config.geracoes:
            break

        ranking = sorted(
            zip(populacao, avaliacoes),
            key=lambda item: item[1].custo_total,
        )
        nova_populacao = [list(individuo) for individuo, _ in ranking[: config.elite]]

        while len(nova_populacao) < config.tamanho_populacao:
            pai_a = selecionar_por_roleta(populacao, avaliacoes, rng)
            pai_b = selecionar_por_roleta(populacao, avaliacoes, rng)

            if rng.random() < config.taxa_crossover:
                filho_a = cruzamento_ordenado(pai_a, pai_b, rng)
                filho_b = cruzamento_ordenado(pai_b, pai_a, rng)
            else:
                filho_a = list(pai_a)
                filho_b = list(pai_b)

            nova_populacao.append(mutacao_por_troca(filho_a, config.taxa_mutacao, rng))
            if len(nova_populacao) < config.tamanho_populacao:
                nova_populacao.append(mutacao_por_troca(filho_b, config.taxa_mutacao, rng))

        populacao = nova_populacao

    avaliacoes_finais = [
        avaliar_rota(individuo, pontos, config.peso_prioridade)
        for individuo in populacao
    ]
    melhor_indice = min(
        range(len(avaliacoes_finais)),
        key=lambda indice: avaliacoes_finais[indice].custo_total,
    )

    return ResultadoAG(
        melhor_rota=tuple(populacao[melhor_indice]),
        avaliacao=avaliacoes_finais[melhor_indice],
        historico=pd.DataFrame(historico),
        config=config,
    )


def gerar_visualizacao_rota(
    resultado: ResultadoAG,
    pontos: pd.DataFrame,
    caminho_saida: str | Path,
) -> Path:
    if go is None:
        raise RuntimeError('Plotly nao esta instalado. Instale as dependencias do projeto.')

    entregas = mapa_pontos(pontos)
    sequencia = [BASE] + [entregas[entrega_id] for entrega_id in resultado.melhor_rota] + [BASE]
    coordenadas_x = [float(ponto['x_km']) for ponto in sequencia]
    coordenadas_y = [float(ponto['y_km']) for ponto in sequencia]
    textos = [
        f"{indice}. {ponto['nome']} ({ponto['id']})"
        for indice, ponto in enumerate(sequencia)
    ]

    figura = go.Figure()
    figura.add_trace(
        go.Scatter(
            x=coordenadas_x,
            y=coordenadas_y,
            mode='lines+markers+text',
            text=[str(indice) for indice in range(len(sequencia))],
            textposition='top center',
            hovertext=textos,
            hoverinfo='text',
            line={'color': '#1F77B4', 'width': 3},
            marker={'size': 11, 'color': '#FF7F0E'},
            name='Rota otimizada',
        )
    )
    figura.update_layout(
        title='Rota otimizada por algoritmo genetico',
        xaxis_title='Distancia leste-oeste (km)',
        yaxis_title='Distancia norte-sul (km)',
        template='plotly_white',
        showlegend=False,
    )

    caminho = Path(caminho_saida)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    figura.write_html(caminho)
    return caminho


def gerar_grafico_convergencia(
    resultado: ResultadoAG,
    caminho_saida: str | Path,
) -> Path:
    if go is None:
        raise RuntimeError('Plotly nao esta instalado. Instale as dependencias do projeto.')

    historico = resultado.historico
    figura = go.Figure()
    figura.add_trace(
        go.Scatter(
            x=historico['geracao'],
            y=historico['melhor_custo'],
            mode='lines',
            line={'color': '#2CA02C', 'width': 3},
            name='Melhor custo',
        )
    )
    figura.add_trace(
        go.Scatter(
            x=historico['geracao'],
            y=historico['custo_medio'],
            mode='lines',
            line={'color': '#D62728', 'width': 2, 'dash': 'dot'},
            name='Custo medio',
        )
    )
    figura.update_layout(
        title='Convergencia do algoritmo genetico',
        xaxis_title='Geracao',
        yaxis_title='Custo composto',
        template='plotly_white',
    )

    caminho = Path(caminho_saida)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    figura.write_html(caminho)
    return caminho


def descrever_rota(rota: Iterable[str], pontos: pd.DataFrame) -> list[str]:
    entregas = mapa_pontos(pontos)
    return [
        f'{posicao:02d}. {entregas[entrega_id]["nome"]} '
        f'({entrega_id}, prioridade {entregas[entrega_id]["prioridade"]})'
        for posicao, entrega_id in enumerate(rota, start=1)
    ]


def salvar_resumo_execucao(
    resultado: ResultadoAG,
    pontos: pd.DataFrame,
    caminho_saida: str | Path,
) -> Path:
    caminho = Path(caminho_saida)
    caminho.parent.mkdir(parents=True, exist_ok=True)

    linhas = [
        'Resumo da execucao do algoritmo genetico',
        '',
        f'Populacao: {resultado.config.tamanho_populacao}',
        f'Geracoes: {resultado.config.geracoes}',
        f'Taxa de crossover: {resultado.config.taxa_crossover:.0%}',
        f'Taxa de mutacao: {resultado.config.taxa_mutacao:.0%}',
        f'Elite preservada: {resultado.config.elite}',
        f'Semente aleatoria: {resultado.config.semente}',
        '',
        f'Custo total: {resultado.avaliacao.custo_total:.2f}',
        f'Distancia total: {resultado.avaliacao.distancia_km:.2f} km',
        f'Penalidade por prioridade: {resultado.avaliacao.penalidade_prioridade:.2f}',
        '',
        'Sequencia de entregas:',
        *descrever_rota(resultado.melhor_rota, pontos),
    ]
    caminho.write_text('\n'.join(linhas), encoding='utf-8')
    return caminho


def executar_exemplo() -> ResultadoAG:
    raiz = caminho_raiz_projeto()
    pontos = carregar_pontos(raiz / 'data' / 'pontos_entrega.csv')
    resultado = executar_algoritmo_genetico(pontos)
    pasta_saida = raiz / 'outputs'

    gerar_visualizacao_rota(resultado, pontos, pasta_saida / 'rota_otimizada.html')
    gerar_grafico_convergencia(resultado, pasta_saida / 'convergencia.html')
    salvar_resumo_execucao(resultado, pontos, pasta_saida / 'resumo_execucao.txt')
    return resultado


def main() -> None:
    resultado = executar_exemplo()
    print('Algoritmo genetico finalizado com sucesso.')
    print(f'Custo total: {resultado.avaliacao.custo_total:.2f}')
    print(f'Distancia total: {resultado.avaliacao.distancia_km:.2f} km')
    print('Arquivos gerados em: outputs/')


if __name__ == '__main__':
    main()
