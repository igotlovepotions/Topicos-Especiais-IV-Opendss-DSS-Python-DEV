# Funções de visualização. Recebem resultados já processados.
# Não consultam nem alteram o OpenDSS.

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch


CORES_FASE = {1: 'tab:red', 2: 'tab:blue', 3: 'tab:green'}
NOME_FASE = {1: 'A', 2: 'B', 3: 'C'}


def plotar_tensao_fases(tensoes_df, pumin=0.93, pumax=1.05, titulo='Tensão por fase'):
    fig, ax = plt.subplots(figsize=(10, 4))
    for fase in (1, 2, 3):
        cols = [c for c in tensoes_df.columns if c.endswith(f'.{fase}')]
        if not cols:
            continue
        df = tensoes_df[cols]
        h = df.index
        ax.fill_between(h, df.min(axis=1), df.max(axis=1),
                        color=CORES_FASE[fase], alpha=0.2,
                        label=f'Fase {NOME_FASE[fase]}')
        ax.plot(h, df.max(axis=1), color=CORES_FASE[fase], linewidth=0.8)
        ax.plot(h, df.min(axis=1), color=CORES_FASE[fase], linewidth=0.8)
    ax.axhline(pumin, color='red', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='red', linestyle='--', linewidth=0.8, label='Limites')
    ax.set_title(titulo)
    ax.set_xlabel('Passo / hora')
    ax.set_ylabel('Tensão (pu)')
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    plt.show()


def plotar_tensao_barras(tensoes_df, pumin=0.93, pumax=1.05, fase=None, titulo=None):
    df = tensoes_df
    if fase is not None:
        df = df.loc[:, df.columns.str.endswith(f'.{fase}')]
    if df.empty:
        print('Não há dados para plotar.')
        return
    barras = df.columns.str.split('.').str[0]
    vmax = df.max().groupby(barras, sort=False).max()
    vmin = df.min().groupby(barras, sort=False).min()
    x = np.arange(len(vmax))
    viola = (vmin < pumin) | (vmax > pumax)
    cores = np.where(viola, 'tab:red', 'tab:blue')

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.vlines(x, vmin, vmax, colors=cores, linewidth=2.5)
    ax.scatter(x, vmax, c=cores, s=12, zorder=3)
    ax.scatter(x, vmin, c=cores, s=12, zorder=3)
    ax.axhline(pumin, color='red', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='red', linestyle='--', linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(vmax.index, rotation=90, fontsize=7)
    ax.set_ylabel('Tensão (pu)')
    ax.set_title(titulo or 'Tensão mínima e máxima por barra')
    ax.grid(alpha=0.3, axis='y')
    ax.legend(handles=[
        Patch(color='tab:blue', label='Dentro dos limites'),
        Patch(color='tab:red', label='Violação')
    ], fontsize=8)
    fig.tight_layout()
    plt.show()


def plotar_carregamento(linha_pu_df, trafo_pu_df, titulo='Carregamento'):
    fig, ax = plt.subplots(figsize=(11, 4))
    h = linha_pu_df.index
    for coluna in linha_pu_df:
        ax.plot(h, linha_pu_df[coluna], color='lightgray', linewidth=0.6)
    if not linha_pu_df.empty:
        pior = linha_pu_df.max().idxmax()
        ax.plot(h, linha_pu_df[pior], color='darkred', linewidth=1.8,
                label=f'Linha mais carregada: {pior}')
    for coluna in trafo_pu_df:
        ax.plot(h, trafo_pu_df[coluna], linewidth=1.3, label=f'Trafo {coluna}')
    topo = max(
        1.1,
        float(linha_pu_df.max().max()) * 1.05 if not linha_pu_df.empty else 1.1,
        float(trafo_pu_df.max().max()) * 1.05 if not trafo_pu_df.empty else 1.1
    )
    ax.axhline(1, color='red', linestyle='--', linewidth=0.8)
    ax.axhspan(1, topo, color='red', alpha=0.07, label='Sobrecarga')
    ax.set_ylim(0, topo)
    ax.set_title(titulo)
    ax.set_xlabel('Passo / hora')
    ax.set_ylabel('Carregamento (pu)')
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, ncol=2)
    fig.tight_layout()
    plt.show()


def plotar_subestacao(sistema, titulo='Subestação'):
    fig, ax = plt.subplots(1, 3, figsize=(14, 3.8))
    h = sistema.index
    ax[0].plot(h, sistema['P_sub'], color='black')
    ax[0].axhline(0, color='black', linewidth=0.7)
    ax[0].set_title('Potência ativa')
    ax[0].set_ylabel('kW')
    ax[1].plot(h, sistema['Q_sub'], color='tab:purple')
    ax[1].set_title('Potência reativa')
    ax[1].set_ylabel('kvar')
    ax[2].plot(h, sistema['perdas_kW'], color='tab:orange')
    ax[2].set_title('Perdas ativas')
    ax[2].set_ylabel('kW')
    fig.suptitle(titulo)
    for a in ax:
        a.set_xlabel('Passo / hora')
        a.grid(alpha=0.3)
    fig.tight_layout()
    plt.show()


def plotar_boxplot_tensao(tensoes_df, pumin=0.93, pumax=1.05, titulo='Distribuição de tensão'):
    if tensoes_df.empty:
        print('Não há dados para plotar.')
        return
    fig, ax = plt.subplots(figsize=(11, 4))
    dados = [tensoes_df.loc[h].dropna() for h in tensoes_df.index]
    bp = ax.boxplot(dados, positions=list(tensoes_df.index), widths=0.6,
                    patch_artist=True, flierprops={'markersize': 3})
    for h, caixa in zip(tensoes_df.index, bp['boxes']):
        fora = ((tensoes_df.loc[h] < pumin).any() or
                (tensoes_df.loc[h] > pumax).any())
        caixa.set_facecolor('tab:red' if fora else 'lightsteelblue')
        caixa.set_alpha(0.7)
    ax.axhline(pumin, color='red', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='red', linestyle='--', linewidth=0.8)
    ax.set_title(titulo)
    ax.set_xlabel('Passo / hora')
    ax.set_ylabel('Tensão (pu)')
    ax.grid(alpha=0.3, axis='y')
    fig.tight_layout()
    plt.show()


def plotar_nos_violam(tensoes_df, pumin=0.93, pumax=1.05, titulo='Nós que violam limites'):
    if tensoes_df.empty:
        print('Não há dados para plotar.')
        return
    fig, ax = plt.subplots(figsize=(12, 4))
    viola = (tensoes_df < pumin) | (tensoes_df > pumax)
    nos_viol = list(viola.columns[viola.any()])
    for coluna in tensoes_df.columns:
        if coluna not in nos_viol:
            ax.plot(tensoes_df.index, tensoes_df[coluna],
                    color='lightgray', linewidth=0.5)
    cmap = plt.cm.tab20
    for i, coluna in enumerate(nos_viol[:20]):
        cor = cmap(i % 20)
        horas = viola.index[viola[coluna]]
        ax.plot(tensoes_df.index, tensoes_df[coluna],
                color=cor, linewidth=1.3, label=coluna)
        ax.scatter(horas, tensoes_df.loc[horas, coluna], color=cor, s=18)
    ax.axhline(pumin, color='red', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='red', linestyle='--', linewidth=0.8)
    if nos_viol:
        ax.legend(fontsize=6, ncol=2, loc='best')
    ax.set_title(titulo)
    ax.set_xlabel('Passo / hora')
    ax.set_ylabel('Tensão (pu)')
    ax.grid(alpha=0.3)
    fig.tight_layout()
    plt.show()
