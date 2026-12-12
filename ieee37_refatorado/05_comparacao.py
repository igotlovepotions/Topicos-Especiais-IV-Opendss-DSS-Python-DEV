# Comparação de resultados já processados.
# Passe os cenários como dicionário: {'Base': resultado_base, 'PV': resultado_pv}.

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display


def comparar_cenarios(cenarios, pumin=0.93, pumax=1.05, titulo='Comparação entre cenários'):
    if len(cenarios) < 2:
        raise ValueError('Informe pelo menos dois cenários para comparar.')

    nomes = list(cenarios)
    cores = {nome: plt.cm.tab10(i % 10) for i, nome in enumerate(nomes)}

    # Tabela de indicadores calculados em cada cenário.
    tabela = pd.DataFrame({
        nome: cenarios[nome]['resumo'] for nome in nomes
    }).T

    # Comparação das curvas ao longo do tempo.
    fig, ax = plt.subplots(2, 2, figsize=(13, 7))
    fig.suptitle(titulo)

    for nome, resultado in cenarios.items():
        sistema = resultado['sistema']
        tensoes = resultado['tensoes']
        linhas = resultado['linha_pu']

        ax[0, 0].plot(sistema.index, sistema['P_sub'],
                      color=cores[nome], label=nome)
        if not tensoes.empty:
            ax[0, 1].plot(tensoes.index, tensoes.max(axis=1),
                          color=cores[nome], label=nome)
        if not linhas.empty:
            ax[1, 0].plot(linhas.index, linhas.max(axis=1),
                          color=cores[nome], label=nome)
        ax[1, 1].plot(sistema.index, sistema['perdas_kW'],
                      color=cores[nome], label=nome)

    ax[0, 0].axhline(0, color='black', linewidth=0.6)
    ax[0, 1].axhline(pumax, color='red', linestyle='--', linewidth=0.8)
    ax[1, 0].axhline(1, color='red', linestyle='--', linewidth=0.8)

    titulos = [
        'Potência na subestação (kW)',
        'Maior tensão (pu)',
        'Maior carregamento de linha (pu)',
        'Perdas ativas (kW)'
    ]
    for eixo, nome_eixo in zip(ax.flat, titulos):
        eixo.set_title(nome_eixo)
        eixo.set_xlabel('Passo / hora')
        eixo.grid(alpha=0.3)
        eixo.legend(fontsize=8)

    fig.tight_layout()
    plt.show()

    # Distribuições dos valores de tensão e carregamento.
    fig, ax = plt.subplots(1, 3, figsize=(15, 4))
    metricas = [
        ('tensoes', 'Tensão (pu)'),
        ('linha_pu', 'Carregamento das linhas (pu)'),
        ('trafo_pu', 'Carregamento dos transformadores (pu)')
    ]

    for eixo, (chave, subtitulo) in zip(ax, metricas):
        dados = []
        nomes_validos = []
        for nome in nomes:
            valores = cenarios[nome][chave].to_numpy().ravel()
            valores = valores[~np.isnan(valores)]
            if valores.size:
                dados.append(valores)
                nomes_validos.append(nome)

        if dados:
            caixas = eixo.boxplot(dados, patch_artist=True,
                                  flierprops={'markersize': 2})
            for caixa, nome in zip(caixas['boxes'], nomes_validos):
                caixa.set_facecolor(cores[nome])
                caixa.set_alpha(0.65)
            eixo.set_xticks(range(1, len(nomes_validos) + 1))
            eixo.set_xticklabels(nomes_validos, rotation=35, ha='right')
        if chave == 'tensoes':
            eixo.axhline(pumin, color='red', linestyle='--', linewidth=0.8)
            eixo.axhline(pumax, color='red', linestyle='--', linewidth=0.8)
        else:
            eixo.axhline(1, color='red', linestyle='--', linewidth=0.8)
        eixo.set_title(subtitulo)
        eixo.grid(alpha=0.3, axis='y')

    fig.tight_layout()
    plt.show()

    display(tabela.round(3))
    return tabela
