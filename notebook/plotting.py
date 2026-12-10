import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

try:
    from IPython.display import display
except ImportError:
    display = print

CORES_FASE = {1: 'tab:red', 2: 'tab:blue', 3: 'tab:green'}
NOME_FASE = {1: 'A', 2: 'B', 3: 'C'}


# ---------------------------------------------------------------- auxiliares

def _fmt(ax, titulo, ylabel, cfg, legenda=True):
    ax.set_title(titulo, fontsize=9)
    ax.set_xlabel('hora', fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    ax.set_xticks(range(0, cfg["simulation_time"], 3))
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.3)
    handles, _ = ax.get_legend_handles_labels()
    if legenda and handles:
        ax.legend(fontsize=7)


def faixa(horas):
    # [0,1,2,5,6] vira "0 a 2, 5 a 6"
    partes, ini, ant = [], None, None
    for h in horas:
        if ini is None:
            ini = ant = h
        elif h == ant + 1:
            ant = h
        else:
            partes.append((ini, ant))
            ini = ant = h
    if ini is not None:
        partes.append((ini, ant))
    return ', '.join(str(a) if a == b else f'{a} a {b}' for a, b in partes)


def _n(x):
    return 1 if isinstance(x, str) else len(x)


# ---------------------------------------------------------------- relatório (prints)

def relatorio(res, cfg):
    s = res["sistema"]
    v = res["tensoes"]
    linha, trafo = res["linha_pu"], res["trafo_pu"]
    P, carga = s["P_sub"], s["carga_kW"]
    pumin, pumax = cfg["pumin"], cfg["pumax"]
    rev = (-P).clip(lower=0)

    print('=' * 70)
    print(f'RELATÓRIO: {cfg["nome"]}')
    print('=' * 70)

    print('\nSUBESTAÇÃO')
    print(f"  Pico de consumo         : {P.max():9.1f} kW às {P.idxmax()} h")
    if rev.max() > 0:
        print(f"  Pico de fluxo reverso   : {rev.max():9.1f} kW às {rev.idxmax()} h")
        print(f"  Horas com fluxo reverso : {faixa(list(P.index[P < 0]))} ({int((P < 0).sum())} h)")
    else:
        print("  Sem fluxo reverso")
    print(f"  Energia entregue        : {P.clip(lower=0).sum():9.1f} kWh")
    print(f"  Energia devolvida       : {rev.sum():9.1f} kWh")

    print('\nENERGIA')
    print(f"  Cargas                  : {carga.sum():9.1f} kWh (pico {carga.max():.1f} kW às {carga.idxmax()} h)")
    if cfg["pv"]:
        pv = cfg["pv_params"]
        print(f"  PV gerado               : {s['pv_kW'].sum():9.1f} kWh (pmpp {pv['pmpp']} kW e kva {pv['kva']} em {_n(pv['nome'])} barras)")
    if cfg["storage"]:
        st = cfg["storage_params"]
        print(f"  Storage descarregado    : {s['sto_kW'].clip(lower=0).sum():9.1f} kWh")
        print(f"  Storage carregado       : {(-s['sto_kW']).clip(lower=0).sum():9.1f} kWh")
        print(f"  Storage dimensionado    : {st['kWrated']} kW e {st['kWhrated']} kWh em {_n(st['nome'])} unidade(s)")
        soc = res.get("sto_soc")
        if isinstance(soc, pd.DataFrame) and soc.shape[1]:
            m = soc.mean(axis=1)
            m = m * 100 if m.max() <= 1.5 else m
            print(f"  SOC médio               : inicial {m.iloc[0]:.0f}%, final {m.iloc[-1]:.0f}%, "
                  f"mínimo {m.min():.0f}%, máximo {m.max():.0f}%")

    print('\nPERDAS')
    print(f"  Ativas                  : {s['perdas_kW'].sum():9.1f} kWh ({100 * s['perdas_kW'].sum() / carga.sum():.2f}% da carga)")
    print(f"  Maior perda             : {s['perdas_kW'].max():9.1f} kW às {s['perdas_kW'].idxmax()} h")
    print(f"  Reativas                : {s['perdas_kvar'].sum():9.1f} kvarh")

    print(f'\nTENSÃO (limites {pumin} a {pumax} pu)')
    no_max, no_min = v.max().idxmax(), v.min().idxmin()
    print(f"  Máxima                  : {v.max().max():.4f} pu no nó {no_max} às {v[no_max].idxmax()} h")
    print(f"  Mínima                  : {v.min().min():.4f} pu no nó {no_min} às {v[no_min].idxmin()} h")
    viol = (v < pumin) | (v > pumax)
    nos = list(viol.columns[viol.any()])
    print(f"  Nós com violação        : {len(nos)} ({int(viol.values.sum())} nós-hora)")
    for n in nos[:8]:
        horas = list(viol.index[viol[n]])
        print(f"     nó {n}: {v.loc[horas, n].min():.3f} a {v.loc[horas, n].max():.3f} pu, horas {faixa(horas)}")
    if len(nos) > 8:
        print(f"     ... e mais {len(nos) - 8} nós")

    print('\nCARREGAMENTO')
    for nome, mat in (('Linhas', linha), ('Trafos', trafo)):
        if mat.shape[1] == 0:
            continue
        pior = mat.max().idxmax()
        sobre = [c for c in mat.columns if (mat[c] > 1).any()]
        print(f"  {nome}: mais carregado {pior} com {mat.max().max():.3f} pu às {mat[pior].idxmax()} h, "
              f"{len(sobre)} sobrecarregado(s)")
        for c in sobre:
            print(f"     {c}: máximo {mat[c].max():.2f} pu, horas {faixa(list(mat.index[mat[c] > 1]))}")
    print()


# ---------------------------------------------------------------- painéis (um por eixo)

def p_subestacao(ax, res, cfg):
    P = res["sistema"]["P_sub"]
    h = np.arange(len(P))
    v = P.values
    ax.plot(h, v, color='k', linewidth=1)
    ax.fill_between(h, v, 0, where=v >= 0, interpolate=True, color='tab:blue', alpha=0.35, label='consumo')
    ax.fill_between(h, v, 0, where=v < 0, interpolate=True, color='tab:red', alpha=0.5, label='fluxo reverso')
    ax.axhline(0, color='k', linewidth=0.8)
    _fmt(ax, 'Potência ativa na subestação', 'kW', cfg)


def p_balanco(ax, res, cfg):
    s = res["sistema"]
    h = np.arange(len(s))
    ax.plot(h, s["carga_kW"], color='k', linewidth=1.5, label='carga')
    if cfg["pv"]:
        ax.fill_between(h, 0, s["pv_kW"], color='tab:orange', alpha=0.35, label='PV')
    if cfg["storage"]:
        sto = s["sto_kW"].values
        ax.fill_between(h, 0, np.clip(sto, 0, None), color='tab:green', alpha=0.5, label='storage descarga')
        ax.fill_between(h, 0, np.clip(sto, None, 0), color='tab:purple', alpha=0.5, label='storage carga')
    ax.plot(h, s["P_sub"], color='tab:blue', linestyle='--', linewidth=1.2, label='subestação')
    ax.axhline(0, color='k', linewidth=0.6)
    _fmt(ax, 'Balanço de potência', 'kW', cfg)


def p_perdas(ax, res, cfg):
    s = res["sistema"]
    h = np.arange(len(s))
    ax.plot(h, s["perdas_kW"], color='tab:purple', label='ativas (kW)')
    ax.plot(h, s["perdas_kvar"], color='tab:gray', label='reativas (kvar)')
    _fmt(ax, 'Perdas no sistema', 'kW / kvar', cfg)


def p_tensao_fase(ax, res, cfg):
    df = res["tensoes"]
    h = df.index
    pumin, pumax = cfg["pumin"], cfg["pumax"]
    for f in (1, 2, 3):
        d = df.loc[:, df.columns.str.endswith(f".{f}")]
        if d.shape[1] == 0:
            continue
        ax.fill_between(h, d.min(axis=1), d.max(axis=1), color=CORES_FASE[f], alpha=0.25, label=f'fase {NOME_FASE[f]}')
        ax.plot(h, d.max(axis=1), color=CORES_FASE[f], linewidth=0.8)
        ax.plot(h, d.min(axis=1), color=CORES_FASE[f], linewidth=0.8)
    baixo = min(df.min().min(), pumin) - 0.01
    cima = max(df.max().max(), pumax) + 0.01
    ax.axhspan(pumax, cima, color='red', alpha=0.08, label='fora do limite')
    ax.axhspan(baixo, pumin, color='red', alpha=0.08)
    ax.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='r', linestyle='--', linewidth=0.8, label='limites')
    ax.set_ylim(baixo, cima)
    _fmt(ax, 'Tensão máxima e mínima por fase', 'p.u.', cfg)


def p_carregamento(ax, res, cfg):
    linha, trafo = res["linha_pu"], res["trafo_pu"]
    h = linha.index
    for c in linha.columns:
        ax.plot(h, linha[c], color='lightgray', linewidth=0.7)
    ax.plot([], [], color='lightgray', label='linhas')
    if linha.shape[1]:
        pior = linha.max().idxmax()
        ax.plot(h, linha[pior], color='darkred', linewidth=1.8, label=f'linha mais carregada ({pior})')
    cores = plt.cm.tab10.colors
    for i, c in enumerate(trafo.columns):
        ax.plot(h, trafo[c], color=cores[i % 10], linewidth=1.4, label=f'trafo {c}')
    topo = np.nanmax([1.1, linha.max().max() * 1.05, trafo.max().max() * 1.05])
    ax.axhspan(1, topo, color='red', alpha=0.08, label='sobrecarga')
    ax.axhline(1, color='r', linestyle='--', linewidth=0.8)
    ax.set_ylim(0, topo)
    _fmt(ax, 'Carregamento (corrente máx / nominal)', 'p.u.', cfg)


def p_soc(ax, res, cfg):
    soc = res.get("sto_soc")
    if cfg["storage"] and isinstance(soc, pd.DataFrame) and soc.shape[1]:
        soc = soc * 100 if soc.max().max() <= 1.5 else soc
        cores = plt.cm.tab10.colors
        for i, c in enumerate(soc.columns):
            ax.plot(soc.index, soc[c], color=cores[i % 10], label=c)
        ax.legend(fontsize=6, ncol=2)
        _fmt(ax, 'Estado de carga dos storages', '% SOC', cfg, legenda=False)
    else:
        res["load_kW"].plot(ax=ax, linewidth=0.8, legend=False)
        _fmt(ax, 'Potência ativa de cada carga', 'kW', cfg)


def p_box_hora(ax, res, cfg):
    # uma caixa por hora; vermelha se algum nó passou do limite naquela hora
    df = res["tensoes"]
    pumin, pumax = cfg["pumin"], cfg["pumax"]
    dados = [df.loc[h].dropna() for h in df.index]
    bp = ax.boxplot(dados, positions=list(df.index), widths=0.6, patch_artist=True,
                    flierprops={'markersize': 3})
    for h, caixa in zip(df.index, bp['boxes']):
        fora = (df.loc[h] < pumin).any() or (df.loc[h] > pumax).any()
        caixa.set_facecolor('tab:red' if fora else 'lightsteelblue')
        caixa.set_alpha(0.7)
    ax.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    ax.legend(handles=[Patch(color='lightsteelblue', label='dentro do limite'),
                       Patch(color='tab:red', label='algum nó fora do limite')], fontsize=7)
    _fmt(ax, 'Tensão por hora (todos os nós)', 'p.u.', cfg, legenda=False)


def p_barras(ax, res, cfg, fase=None):
    # tensão mínima e máxima do dia em cada barra
    df = res["tensoes"]
    if fase:
        df = df.loc[:, df.columns.str.endswith(f".{fase}")]
    barra = df.columns.str.split(".").str[0]
    vmax = df.max().groupby(barra.values, sort=False).max()
    vmin = df.min().groupby(barra.values, sort=False).min()
    x = np.arange(len(vmax))
    viola = (vmin < cfg["pumin"]) | (vmax > cfg["pumax"])
    cor = list(np.where(viola, "tab:red", "tab:blue"))
    ax.vlines(x, vmin, vmax, colors=cor, linewidth=3)
    ax.scatter(x, vmax, color=cor, s=12, zorder=3)
    ax.scatter(x, vmin, color=cor, s=12, zorder=3)
    ax.axhline(cfg["pumin"], color='r', linestyle='--', linewidth=0.8)
    ax.axhline(cfg["pumax"], color='r', linestyle='--', linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(vmax.index, rotation=90, fontsize=7)
    ax.legend(handles=[Patch(color='tab:blue', label='dentro do limite'),
                       Patch(color='tab:red', label='violou o limite')], fontsize=7)
    titulo = 'Tensão mínima e máxima por barra' + (f' (fase {NOME_FASE[fase]})' if fase else '')
    ax.set_title(titulo, fontsize=9)
    ax.set_ylabel('p.u.', fontsize=8)
    ax.tick_params(axis='y', labelsize=8)
    ax.grid(alpha=0.3, axis='y')


def p_nos_violam(ax, res, cfg):
    df = res["tensoes"]
    pumin, pumax = cfg["pumin"], cfg["pumax"]
    viola = (df < pumin) | (df > pumax)
    nos_viol = list(viola.columns[viola.any()])
    for c in df.columns:
        if c not in nos_viol:
            ax.plot(df.index, df[c], color='lightgray', linewidth=0.7)
    cmap = plt.cm.tab20
    for i, c in enumerate(nos_viol[:20]):                 # no máximo 20 nós coloridos
        horas = viola.index[viola[c]]
        ax.plot(df.index, df[c], color=cmap(i % 20), linewidth=1.4, label=c)
        ax.scatter(horas, df.loc[horas, c], color=cmap(i % 20), s=20, zorder=3)
    ax.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    ax.legend(fontsize=6, ncol=2, loc='lower left')
    _fmt(ax, 'Nós que violam (em cor) e os demais (cinza)', 'p.u.', cfg, legenda=False)


# ---------------------------------------------------------------- figuras

def plotar(res, cfg):
    relatorio(res, cfg)

    # figura 1: visão geral
    fig, ax = plt.subplots(2, 3, figsize=(17, 8))
    fig.suptitle(f'{cfg["nome"]}: visão geral', fontsize=11)
    p_subestacao(ax[0, 0], res, cfg)
    p_balanco(ax[0, 1], res, cfg)
    p_perdas(ax[0, 2], res, cfg)
    p_tensao_fase(ax[1, 0], res, cfg)
    p_carregamento(ax[1, 1], res, cfg)
    p_soc(ax[1, 2], res, cfg)
    plt.tight_layout()
    plt.show()

    # figura 2: tensão em detalhe
    fig, ax = plt.subplots(1, 3, figsize=(18, 4.8))
    fig.suptitle(f'{cfg["nome"]}: tensão em detalhe', fontsize=11)
    p_box_hora(ax[0], res, cfg)
    p_barras(ax[1], res, cfg)
    p_nos_violam(ax[2], res, cfg)
    plt.tight_layout()
    plt.show()

    # figura 3: PV e storage (kW e kvar lado a lado)
    blocos = []
    if cfg["pv"]:
        blocos.append(('PV', 'pv_kW', 'pv_kvar'))
    if cfg["storage"]:
        blocos.append(('Storage', 'sto_kW', 'sto_kvar'))
    if blocos:
        fig, ax = plt.subplots(len(blocos), 2, figsize=(14, 4 * len(blocos)), squeeze=False)
        for i, (nome, kw, kvar) in enumerate(blocos):
            for j, (chave, un) in enumerate(((kw, 'kW'), (kvar, 'kvar'))):
                if chave in res and res[chave].shape[1]:
                    res[chave].plot(ax=ax[i, j], linewidth=1, legend=False)
                    ax[i, j].legend(fontsize=6, ncol=4)
                _fmt(ax[i, j], f'{nome}: potência {"ativa" if un == "kW" else "reativa"}', un, cfg, legenda=False)
        plt.tight_layout()
        plt.show()


# gráficos soltos (um por vez)

def _sozinho(painel, res, cfg, w=10, h=4.5, **kw):
    fig, ax = plt.subplots(figsize=(w, h))
    painel(ax, res, cfg, **kw)
    plt.tight_layout()
    plt.show()


def boxplot_tensao_hora(res, cfg):
    _sozinho(p_box_hora, res, cfg)


def plota_violacoes(res, cfg):
    _sozinho(p_nos_violam, res, cfg)


def plot_tensao_barras(res, cfg, fase=None):
    _sozinho(p_barras, res, cfg, w=12, h=4, fase=fase)


# ---------------------------------------------------------------- comparação entre cenários

MENOR_MELHOR = {'V máx (pu)', 'nós-hora com sobretensão', 'nós-hora com subtensão', 'linhas sobrecarregadas',
                'carreg. máx linha (pu)', 'trafos sobrecarregados', 'carreg. máx trafo (pu)',
                'fluxo reverso máx (kW)', 'horas com fluxo reverso', 'perdas (kWh)', 'perdas (% da carga)'}
MAIOR_MELHOR = {'V mín (pu)', 'energia do PV (kWh)'}


def _cor_linha(linha):
    estilos = []
    for v in linha:
        if v == 0 or pd.isna(v):
            estilos.append('')
        elif (linha.name in MENOR_MELHOR and v < 0) or (linha.name in MAIOR_MELHOR and v > 0):
            estilos.append('background-color: #c8f7c5')       # melhorou
        elif linha.name in MENOR_MELHOR or linha.name in MAIOR_MELHOR:
            estilos.append('background-color: #f7c5c5')       # piorou
        else:
            estilos.append('')
    return estilos


def comparar_cenarios(resultados, nomes=None, titulo='', base=None):
    nomes = [n for n in (nomes or list(resultados)) if n in resultados]
    base = base or nomes[0]
    cfg = resultados[nomes[0]]["cfg"]
    cor = {n: plt.cm.tab10(i % 10) for i, n in enumerate(nomes)}

    # curvas por hora, uma cor por cenário
    fig, ax = plt.subplots(2, 2, figsize=(14, 8))
    fig.suptitle(titulo or 'Comparação entre cenários', fontsize=11)
    for n in nomes:
        r = resultados[n]
        h = r["sistema"].index
        ax[0, 0].plot(h, r["sistema"]["P_sub"], color=cor[n], label=n)
        ax[0, 1].plot(h, r["tensoes"].max(axis=1), color=cor[n], label=n)
        ax[1, 0].plot(h, r["linha_pu"].max(axis=1), color=cor[n], label=n)
        ax[1, 1].plot(h, r["sistema"]["perdas_kW"], color=cor[n], label=n)
    lo, hi = ax[0, 0].get_ylim()
    if lo < 0:
        ax[0, 0].axhspan(lo, 0, color='red', alpha=0.07, label='fluxo reverso')
        ax[0, 0].set_ylim(lo, hi)
    ax[0, 0].axhline(0, color='k', linewidth=0.6)
    ax[0, 1].axhline(cfg["pumax"], color='r', linestyle='--', linewidth=0.8, label='limite')
    ax[1, 0].axhline(1, color='r', linestyle='--', linewidth=0.8, label='limite')
    _fmt(ax[0, 0], 'Potência na subestação', 'kW', cfg)
    _fmt(ax[0, 1], 'Maior tensão do sistema', 'p.u.', cfg)
    _fmt(ax[1, 0], 'Linha mais carregada', 'p.u.', cfg)
    _fmt(ax[1, 1], 'Perdas ativas', 'kW', cfg)
    plt.tight_layout()
    plt.show()

    # box plots lado a lado
    fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
    for a, (qual, tit) in zip(ax, (("tensoes", 'Tensão'), ("linha_pu", 'Carregamento das linhas'),
                                   ("trafo_pu", 'Carregamento dos trafos'))):
        dados = []
        for n in nomes:
            d = resultados[n][qual].values.flatten()
            dados.append(d[~np.isnan(d)])
        bp = a.boxplot(dados, patch_artist=True, flierprops={'markersize': 3})
        for caixa, n in zip(bp['boxes'], nomes):
            caixa.set_facecolor(cor[n])
            caixa.set_alpha(0.7)
        a.set_xticklabels(nomes, rotation=45, fontsize=8)
        if qual == "tensoes":
            a.axhline(cfg["pumin"], color='r', linestyle='--', linewidth=0.8)
            a.axhline(cfg["pumax"], color='r', linestyle='--', linewidth=0.8)
        else:
            a.axhline(1.0, color='r', linestyle='--', linewidth=0.8)
        a.set_title(tit + ' (p.u.)', fontsize=9)
        a.tick_params(axis='y', labelsize=8)
        a.grid(alpha=0.3, axis='y')
    plt.tight_layout()
    plt.show()

    # barras
    tab = pd.DataFrame({n: resultados[n]["resumo"] for n in nomes})
    cols = ['fluxo reverso máx (kW)', 'nós-hora com sobretensão', 'perdas (% da carga)', 'carreg. máx linha (pu)']
    fig, ax = plt.subplots(1, 4, figsize=(18, 4))
    for a, c in zip(ax, cols):
        barras = a.bar(range(len(nomes)), tab.loc[c].astype(float).values, color=[cor[n] for n in nomes])
        a.bar_label(barras, fmt='%.1f', fontsize=7)
        a.set_xticks(range(len(nomes)))
        a.set_xticklabels(nomes, rotation=45, fontsize=8)
        a.set_title(c, fontsize=9)
        a.tick_params(axis='y', labelsize=8)
        a.grid(alpha=0.3, axis='y')
    plt.tight_layout()
    plt.show()

    # tabelas: valores e diferença contra o cenário base (verde melhorou, vermelho piorou)
    display(tab.round(2))
    if len(nomes) > 1:
        print(f'\nDiferença contra {base} (verde melhorou, vermelho piorou):')
        delta = tab.sub(tab[base], axis=0).drop(columns=base).round(2)
        try:
            display(delta.style.apply(_cor_linha, axis=1))
        except Exception:
            display(delta)


# gráficos de comparação antigos, mantidos com o mesmo nome
def boxplot_cenarios(resultados, qual="tensoes", nomes=None):
    nomes = nomes or list(resultados)
    cfg = resultados[nomes[0]]["cfg"]
    dados = []
    for nome in nomes:
        d = resultados[nome][qual].values.flatten()
        dados.append(d[~np.isnan(d)])
    fig, ax = plt.subplots(figsize=(1.2 * len(nomes) + 3, 4))
    ax.boxplot(dados)
    ax.set_xticklabels(nomes, rotation=45, fontsize=8)
    if qual == "tensoes":
        ax.axhline(cfg["pumin"], color='r', linestyle='--', linewidth=0.8)
        ax.axhline(cfg["pumax"], color='r', linestyle='--', linewidth=0.8)
    else:
        ax.axhline(1.0, color='r', linestyle='--', linewidth=0.8)
    ax.set_title(f'Comparação entre cenários: {qual}', fontsize=9)
    ax.set_ylabel('p.u.', fontsize=8)
    plt.tight_layout()
    plt.show()