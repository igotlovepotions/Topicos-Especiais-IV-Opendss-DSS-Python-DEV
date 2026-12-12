import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display


def montar_resultado_daily(DSSCircuit, onlytrafo, Loadnames, Linenames,
                           Total_Act_Power, Total_React_Power,
                           Total_Act_Losses, Total_React_Losses,
                           busVpuA, busVpuB, busVpuC,
                           All_Wdg_Amp, Load_kW, Load_kvar, Line_Max_Amp):
    """Organiza os dados das 24h em um dicionário isolado do cenário."""
    nodesA = DSSCircuit.AllNodeNamesByPhase(1)
    nodesB = DSSCircuit.AllNodeNamesByPhase(2)
    nodesC = DSSCircuit.AllNodeNamesByPhase(3)

    df_vA = pd.DataFrame(np.vstack(busVpuA), columns=nodesA)
    df_vB = pd.DataFrame(np.vstack(busVpuB), columns=nodesB)
    df_vC = pd.DataFrame(np.vstack(busVpuC), columns=nodesC)

    # Remove reguladores de tensão (mesmo filtro que você já usa)
    df_vA = df_vA.drop(columns=[c for c in df_vA.columns if c.startswith('reg')], errors='ignore')
    df_vB = df_vB.drop(columns=[c for c in df_vB.columns if c.startswith('reg')], errors='ignore')
    df_vC = df_vC.drop(columns=[c for c in df_vC.columns if c.startswith('reg')], errors='ignore')

    # Carregamento dos transformadores (HV - winding 1, fases A, B, C)
    n_trafos = len(onlytrafo)
    trafo_pu = np.zeros((n_trafos, 24))
    for itrafo, trafo in enumerate(onlytrafo):
        DSSCircuit.SetActiveElement(f'Transformer.{trafo}')
        amp_rate = DSSCircuit.ActiveElement.NormalAmps
        if amp_rate > 0:
            i_a = np.sqrt(All_Wdg_Amp[itrafo, :, 0]**2 + All_Wdg_Amp[itrafo, :, 1]**2)
            i_b = np.sqrt(All_Wdg_Amp[itrafo, :, 8]**2 + All_Wdg_Amp[itrafo, :, 9]**2)
            i_c = np.sqrt(All_Wdg_Amp[itrafo, :, 16]**2 + All_Wdg_Amp[itrafo, :, 17]**2)
            trafo_pu[itrafo, :] = np.maximum.reduce([i_a, i_b, i_c]) / amp_rate

    df_trafo_pu = pd.DataFrame(trafo_pu.T, columns=onlytrafo) if n_trafos > 0 else pd.DataFrame()

    # Carregamento das linhas em p.u.
    linha_pu = np.zeros((len(Linenames), 24))
    for iline, line in enumerate(Linenames):
        DSSCircuit.SetActiveElement(f'Line.{line}')
        amp_rate = DSSCircuit.ActiveElement.NormalAmps
        if amp_rate > 0:
            linha_pu[iline, :] = Line_Max_Amp[iline, :] / amp_rate
    df_linha_pu = pd.DataFrame(linha_pu.T, columns=Linenames) if len(Linenames) > 0 else pd.DataFrame()

    # Junta tensões para métricas gerais
    df_tensoes_todas = pd.concat([df_vA, df_vB, df_vC], axis=1)

    P_sub = np.array(Total_Act_Power, dtype=float)
    Q_sub = np.array(Total_React_Power, dtype=float)
    perdas_kW = np.array(Total_Act_Losses, dtype=float)

    resumo = {
        'V mín (pu)': float(np.nanmin(df_tensoes_todas.values)),
        'V máx (pu)': float(np.nanmax(df_tensoes_todas.values)),
        'Energia ativa (kWh)': float(np.sum(P_sub)),
        'Perdas ativas (kWh)': float(np.sum(perdas_kW)),
        'Carreg. máx linha (pu)': float(np.nanmax(df_linha_pu.values)) if not df_linha_pu.empty else np.nan,
        'Carreg. máx trafo (pu)': float(np.nanmax(df_trafo_pu.values)) if not df_trafo_pu.empty else np.nan,
    }

    return {
        'vA': df_vA,
        'vB': df_vB,
        'vC': df_vC,
        'tensoes': df_tensoes_todas,
        'linha_pu': df_linha_pu,
        'trafo_pu': df_trafo_pu,
        'df_load_kW': pd.DataFrame(Load_kW.T, columns=Loadnames),
        'df_load_kvar': pd.DataFrame(Load_kvar.T, columns=Loadnames),
        'P_sub': P_sub,
        'Q_sub': Q_sub,
        'perdas_kW': perdas_kW,
        'perdas_kvar': np.array(Total_React_Losses, dtype=float),
        'resumo': resumo,
    }


def plotar_cenario_daily(res, titulo='Cenário'):
    """Gráficos padrão de um cenário 24h."""
    for fase_label, key in [('phase 1', 'vA'), ('phase 2', 'vB'), ('phase 3', 'vC')]:
        ax = res[key].plot(figsize=(6, 3))
        plt.title(f'{titulo} - Voltage at all nodes - {fase_label}', fontsize=9)
        plt.legend(fontsize=6, loc='upper left')
        plt.yticks(fontsize=8)
        plt.xlabel('hour', fontsize=8)
        plt.ylabel('p.u.', fontsize=8)
        plt.xticks([0, 3, 6, 9, 12, 15, 18, 21, 24], fontsize=8)
    plt.show()

    if not res['trafo_pu'].empty:
        ax = res['trafo_pu'].plot(figsize=(6, 3))
        plt.title(f'{titulo} - Transformer Maximum Amps Loading', fontsize=9)
        plt.legend(fontsize=6, loc='upper left')
        plt.yticks(fontsize=8)
        plt.xlabel('hour', fontsize=8)
        plt.ylabel('p.u.', fontsize=8)
        plt.xticks([0, 3, 6, 9, 12, 15, 18, 21, 24], fontsize=8)
        plt.show()

    plt.figure(figsize=(15, 4))
    plt.suptitle(f'{titulo} - Power at the substation')

    plt.subplot(1, 3, 1)
    plt.plot(res['P_sub'])
    plt.title('Circuit active power', fontsize=9)
    plt.xlabel('hour', fontsize=8)
    plt.ylabel('kW', fontsize=8)
    plt.xticks([0, 3, 6, 9, 12, 15, 18, 21, 24], fontsize=8)

    plt.subplot(1, 3, 2)
    plt.plot(res['Q_sub'])
    plt.title('Circuit reactive power', fontsize=9)
    plt.xlabel('hour', fontsize=8)
    plt.ylabel('kvar', fontsize=8)
    plt.xticks([0, 3, 6, 9, 12, 15, 18, 21, 24], fontsize=8)

    plt.subplot(1, 3, 3)
    pct_losses = [abs(l / p) * 100 if p != 0 else 0.0
                  for l, p in zip(res['perdas_kW'], res['P_sub'])]
    plt.plot(pct_losses)
    plt.title('Circuit total active losses', fontsize=9)
    plt.xlabel('hour', fontsize=8)
    plt.ylabel('%', fontsize=8)
    plt.xticks([0, 3, 6, 9, 12, 15, 18, 21, 24], fontsize=8)

    plt.tight_layout()
    plt.show()


def comparar_cenarios(resultados):
    """Comparação única: tabela de indicadores + gráficos comparativos."""
    nomes = list(resultados.keys())
    tabela = pd.DataFrame({nome: resultados[nome]['resumo'] for nome in nomes}).T
    display(tabela.round(3))

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for nome in nomes:
        r = resultados[nome]
        axes[0].plot(r['P_sub'], label=nome)
        axes[1].plot(r['perdas_kW'], label=nome)
        axes[2].plot(r['tensoes'].max(axis=1), label=f'{nome} (máx)')

    axes[0].set_title('Potência ativa na subestação (kW)', fontsize=9)
    axes[0].set_xlabel('hour', fontsize=8)
    axes[0].legend(fontsize=7)

    axes[1].set_title('Perdas ativas (kW)', fontsize=9)
    axes[1].set_xlabel('hour', fontsize=8)
    axes[1].legend(fontsize=7)

    axes[2].set_title('Maior tensão no sistema (p.u.)', fontsize=9)
    axes[2].set_xlabel('hour', fontsize=8)
    axes[2].axhline(1.05, color='r', linestyle='--', linewidth=0.8)
    axes[2].legend(fontsize=7)

    for ax in axes:
        ax.set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 24])
        ax.tick_params(labelsize=8)

    plt.tight_layout()
    plt.show()
    return tabela
# plotting.py (versão única, sem config)

# Junta o plotting bonito (relatório, painéis, comparação com tabela de diferença)
# com o que só o plotting novo tinha (tensão por nó em cada fase, extremos, Q da
# subestação, perdas em %, trafos e linhas separados, cargas kW e kvar, PV, storage e SOC).

# Não usa cfg. Tudo que antes vinha do cfg agora é argumento solto:
#     plotar(res, nome, pumin, pumax)
#     comparar(resultados, pumin=pumin, pumax=pumax)

# Formato esperado de res (o mesmo que o powerflow já devolve):
#     tensoes, linha_pu, trafo_pu            DataFrame (uma linha por hora)
#     sistema                                DataFrame com P_sub, Q_sub, perdas_kW, perdas_kvar,
#                                            carga_kW, carga_kvar, pv_kW, pv_kvar, sto_kW, sto_kvar
#     load_kW, load_kvar, pv_kW, pv_kvar, sto_kW, sto_kvar   DataFrame (uma coluna por elemento)
#     sto_soc (opcional)                     DataFrame em % (uma coluna por storage)
# """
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


# ===================================================================== auxiliares

def _T(res):
    # número de horas simuladas
    return len(res["sistema"])


def _tem(res, chave):
    # True se existe a tabela e ela tem pelo menos uma coluna (PV e storage vazios dão False)
    d = res.get(chave)
    return isinstance(d, pd.DataFrame) and d.shape[1] > 0


def _fmt(ax, titulo, ylabel, T, legenda=True):
    ax.set_title(titulo, fontsize=9)
    ax.set_xlabel('hora', fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    ax.set_xticks(range(0, T, 3))
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.3)
    handles, _ = ax.get_legend_handles_labels()
    if legenda and handles:
        ax.legend(fontsize=7)


def _soc_pct(soc):
    # OpenDSS devolve %stored já em %, mas se vier em fração (0 a 1) converte
    return soc * 100 if soc.max().max() <= 1.5 else soc


def _tensoes(res):
    # tira nós que ficaram sem tensão o dia todo (ilhas sem fonte viram NaN)
    return res["tensoes"].dropna(axis=1, how='all')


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


def _resumo(res, pumin, pumax):
    # indicadores de um cenário, usados na comparação (mesmas chaves do metrics.resumo)
    v, s = _tensoes(res), res["sistema"]
    linha, trafo, P = res["linha_pu"], res["trafo_pu"], s["P_sub"]
    carga = s["carga_kW"].sum()
    return {
        'V máx (pu)'                : v.max().max(),
        'V mín (pu)'                : v.min().min(),
        'nós-hora com sobretensão'  : int((v > pumax).values.sum()),
        'nós-hora com subtensão'    : int((v < pumin).values.sum()),
        'linhas sobrecarregadas'    : int((linha > 1).any().sum()),
        'carreg. máx linha (pu)'    : linha.max().max(),
        'trafos sobrecarregados'    : int((trafo > 1).any().sum()),
        'carreg. máx trafo (pu)'    : trafo.max().max(),
        'fluxo reverso máx (kW)'    : max(0.0, -P.min()),
        'horas com fluxo reverso'   : int((P < 0).sum()),
        'energia das cargas (kWh)'  : carga,
        'energia do PV (kWh)'       : s["pv_kW"].sum(),
        'storage descarregado (kWh)': s["sto_kW"].clip(lower=0).sum(),
        'perdas (kWh)'              : s["perdas_kW"].sum(),
        'perdas (% da carga)'       : 100 * s["perdas_kW"].sum() / carga if carga else float('nan'),
    }


# ===================================================================== relatório (prints)

def relatorio(res, nome='cenário', pumin=0.93, pumax=1.05):
    s, v = res["sistema"], _tensoes(res)
    linha, trafo = res["linha_pu"], res["trafo_pu"]
    P, Q, carga = s["P_sub"], s["Q_sub"], s["carga_kW"]
    rev = (-P).clip(lower=0)

    print('=' * 70)
    print(f'RELATÓRIO: {nome}')
    print('=' * 70)

    print('\nSUBESTAÇÃO')
    print(f"  Pico de consumo         : {P.max():9.1f} kW às {P.idxmax()} h")
    if rev.max() > 0:
        print(f"  Pico de fluxo reverso   : {rev.max():9.1f} kW às {rev.idxmax()} h")
        print(f"  Horas com fluxo reverso : {faixa(list(P.index[P < 0]))} ({int((P < 0).sum())} h)")
    else:
        print("  Sem fluxo reverso")
    print(f"  Reativo (máx / mín)     : {Q.max():9.1f} / {Q.min():.1f} kvar")
    print(f"  Energia entregue        : {P.clip(lower=0).sum():9.1f} kWh")
    print(f"  Energia devolvida       : {rev.sum():9.1f} kWh")

    print('\nENERGIA')
    print(f"  Cargas                  : {carga.sum():9.1f} kWh (pico {carga.max():.1f} kW às {carga.idxmax()} h)")
    if _tem(res, "pv_kW"):
        print(f"  PV gerado               : {s['pv_kW'].sum():9.1f} kWh em {res['pv_kW'].shape[1]} sistema(s), "
              f"pico {s['pv_kW'].max():.1f} kW às {s['pv_kW'].idxmax()} h")
    if _tem(res, "sto_kW"):
        print(f"  Storage descarregado    : {s['sto_kW'].clip(lower=0).sum():9.1f} kWh")
        print(f"  Storage carregado       : {(-s['sto_kW']).clip(lower=0).sum():9.1f} kWh")
        if _tem(res, "sto_soc"):
            m = _soc_pct(res["sto_soc"]).mean(axis=1)
            print(f"  SOC médio               : inicial {m.iloc[0]:.0f}%, final {m.iloc[-1]:.0f}%, "
                  f"mínimo {m.min():.0f}%, máximo {m.max():.0f}%")

    print('\nPERDAS')
    pct = 100 * s['perdas_kW'].sum() / carga.sum() if carga.sum() else float('nan')
    print(f"  Ativas                  : {s['perdas_kW'].sum():9.1f} kWh ({pct:.2f}% da carga)")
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
    for rotulo, mat in (('Linhas', linha), ('Trafos', trafo)):
        if mat.shape[1] == 0:
            continue
        pior = mat.max().idxmax()
        sobre = [c for c in mat.columns if (mat[c] > 1).any()]
        print(f"  {rotulo}: mais carregado {pior} com {mat.max().max():.3f} pu às {mat[pior].idxmax()} h, "
              f"{len(sobre)} sobrecarregado(s)")
        for c in sobre:
            print(f"     {c}: máximo {mat[c].max():.2f} pu, horas {faixa(list(mat.index[mat[c] > 1]))}")
    print()


# ===================================================================== painéis (um por eixo)

def p_subestacao(ax, res):
    P = res["sistema"]["P_sub"]
    h = np.arange(len(P))
    v = P.values
    ax.plot(h, v, color='k', linewidth=1)
    ax.fill_between(h, v, 0, where=v >= 0, interpolate=True, color='tab:blue', alpha=0.35, label='consumo')
    ax.fill_between(h, v, 0, where=v < 0, interpolate=True, color='tab:red', alpha=0.5, label='fluxo reverso')
    ax.axhline(0, color='k', linewidth=0.8)
    _fmt(ax, 'Potência ativa na subestação', 'kW', len(P))


def p_reativa(ax, res):
    Q = res["sistema"]["Q_sub"]
    ax.plot(np.arange(len(Q)), Q.values, color='tab:orange')
    ax.axhline(0, color='k', linewidth=0.6)
    _fmt(ax, 'Potência reativa na subestação', 'kvar', len(Q))


def p_balanco(ax, res):
    s = res["sistema"]
    h = np.arange(len(s))
    ax.plot(h, s["carga_kW"], color='k', linewidth=1.5, label='carga')
    if _tem(res, "pv_kW"):
        ax.fill_between(h, 0, s["pv_kW"], color='tab:orange', alpha=0.35, label='PV')
    if _tem(res, "sto_kW"):
        sto = s["sto_kW"].values
        ax.fill_between(h, 0, np.clip(sto, 0, None), color='tab:green', alpha=0.5, label='storage descarga')
        ax.fill_between(h, 0, np.clip(sto, None, 0), color='tab:purple', alpha=0.5, label='storage carga')
    ax.plot(h, s["P_sub"], color='tab:blue', linestyle='--', linewidth=1.2, label='subestação')
    ax.axhline(0, color='k', linewidth=0.6)
    _fmt(ax, 'Balanço de potência', 'kW', len(s))


def p_perdas(ax, res):
    s = res["sistema"]
    h = np.arange(len(s))
    ax.plot(h, s["perdas_kW"], color='tab:purple', label='ativas (kW)')
    ax.plot(h, s["perdas_kvar"], color='tab:gray', label='reativas (kvar)')
    _fmt(ax, 'Perdas no sistema', 'kW / kvar', len(s))


def p_perdas_pct(ax, res):
    # em % da carga (e não da potência da subestação, que passa por zero quando há fluxo reverso)
    s = res["sistema"]
    pct = (100 * s["perdas_kW"] / s["carga_kW"].replace(0, np.nan)).values
    ax.plot(np.arange(len(s)), pct, color='tab:purple')
    _fmt(ax, 'Perdas ativas (% da carga)', '%', len(s))


def p_tensao_fase(ax, res, pumin, pumax):
    # faixa entre a menor e a maior tensão de cada fase, mais o máximo e mínimo geral
    df = _tensoes(res)
    h = df.index
    for f in (1, 2, 3):
        d = df.loc[:, df.columns.str.endswith(f".{f}")]
        if d.shape[1] == 0:
            continue
        ax.fill_between(h, d.min(axis=1), d.max(axis=1), color=CORES_FASE[f], alpha=0.25, label=f'fase {NOME_FASE[f]}')
        ax.plot(h, d.max(axis=1), color=CORES_FASE[f], linewidth=0.8)
        ax.plot(h, d.min(axis=1), color=CORES_FASE[f], linewidth=0.8)
    ax.plot(h, df.max(axis=1), color='k', linewidth=1.0, linestyle='-.', label='máx geral')
    ax.plot(h, df.min(axis=1), color='k', linewidth=1.0, linestyle=':', label='mín geral')
    baixo = min(df.min().min(), pumin) - 0.01
    cima = max(df.max().max(), pumax) + 0.01
    ax.axhspan(pumax, cima, color='red', alpha=0.08, label='fora do limite')
    ax.axhspan(baixo, pumin, color='red', alpha=0.08)
    ax.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='r', linestyle='--', linewidth=0.8, label='limites')
    ax.set_ylim(baixo, cima)
    _fmt(ax, 'Tensão máxima e mínima por fase', 'p.u.', _T(res))


def p_tensao_nos_fase(ax, res, fase, pumin, pumax, legenda_nos=False):
    # todos os nós de uma fase, com o de maior máximo e o de menor mínimo em destaque
    df = _tensoes(res)
    d = df.loc[:, df.columns.str.endswith(f".{fase}")]
    if d.shape[1] == 0:
        ax.set_title(f'Fase {NOME_FASE[fase]}: sem nós', fontsize=9)
        return
    for c in d.columns:
        ax.plot(d.index, d[c], color=CORES_FASE[fase], linewidth=0.7, alpha=0.55,
                label=c if legenda_nos else None)
    no_max, no_min = d.max().idxmax(), d.min().idxmin()
    ax.plot(d.index, d[no_max], color='k', linewidth=1.6, label=f'máx: {no_max}')
    ax.plot(d.index, d[no_min], color='k', linewidth=1.6, linestyle=':', label=f'mín: {no_min}')
    ax.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    _fmt(ax, f'Tensão em cada nó, fase {NOME_FASE[fase]}', 'p.u.', _T(res), legenda=False)
    if legenda_nos:
        ax.legend(fontsize=5, ncol=2, loc='center left', bbox_to_anchor=(1, 0.5))
    else:
        ax.legend(fontsize=7)


def p_extremos(ax, res, pumin, pumax):
    # todos os nós em cinza, o de maior máximo e o de menor mínimo em destaque
    df = _tensoes(res)
    no_max, no_min = df.max().idxmax(), df.min().idxmin()
    ax.plot(df.index, df.values, color='lightgray', linewidth=0.6)
    ax.plot(df.index, df[no_max], linewidth=1.6, color='tab:red', label=f'máx: {no_max}')
    ax.plot(df.index, df[no_min], linewidth=1.6, color='tab:blue', label=f'mín: {no_min}')
    ax.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    _fmt(ax, 'Tensão por nó (extremos)', 'p.u.', _T(res))


def p_carregamento(ax, res):
    # linhas em cinza, a mais carregada em vermelho escuro, trafos coloridos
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
    _fmt(ax, 'Carregamento (corrente máx / nominal)', 'p.u.', _T(res))


def p_linhas(ax, res, destaque=5):
    # todas as linhas em cinza e as 'destaque' mais carregadas coloridas
    linha = res["linha_pu"]
    h = linha.index
    top = list(linha.max().sort_values(ascending=False).index[:destaque])
    for c in linha.columns:
        if c not in top:
            ax.plot(h, linha[c], color='lightgray', linewidth=0.7)
    cores = plt.cm.tab10.colors
    for i, c in enumerate(top):
        ax.plot(h, linha[c], color=cores[i % 10], linewidth=1.4, label=c)
    ax.axhline(1, color='r', linestyle='--', linewidth=0.8, label='nominal')
    _fmt(ax, f'Carregamento das linhas ({destaque} mais carregadas em cor)', 'p.u.', _T(res))


def p_trafos(ax, res):
    trafo = res["trafo_pu"]
    cores = plt.cm.tab10.colors
    for i, c in enumerate(trafo.columns):
        ax.plot(trafo.index, trafo[c], color=cores[i % 10], linewidth=1.4, label=c)
    ax.axhline(1, color='r', linestyle='--', linewidth=0.8, label='nominal')
    _fmt(ax, 'Carregamento dos trafos', 'p.u.', _T(res))


def p_cargas(ax, res, chave='load_kW', unidade='kW'):
    res[chave].plot(ax=ax, linewidth=0.8, legend=False)
    titulo = 'Potência ativa de cada carga' if unidade == 'kW' else 'Potência reativa de cada carga'
    _fmt(ax, titulo, unidade, _T(res), legenda=False)


def p_soc(ax, res):
    # SOC dos storages; sem SOC (ou sem storage) mostra a potência de cada carga
    if _tem(res, "sto_soc"):
        soc = _soc_pct(res["sto_soc"])
        cores = plt.cm.tab10.colors
        for i, c in enumerate(soc.columns):
            ax.plot(soc.index, soc[c], color=cores[i % 10], label=c)
        ax.legend(fontsize=6, ncol=2)
        _fmt(ax, 'Estado de carga dos storages', '% SOC', _T(res), legenda=False)
    else:
        p_cargas(ax, res)


def p_box_hora(ax, res, pumin, pumax):
    # uma caixa por hora; vermelha se algum nó passou do limite naquela hora
    df = _tensoes(res)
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
    _fmt(ax, 'Tensão por hora (todos os nós)', 'p.u.', _T(res), legenda=False)


def p_barras(ax, res, pumin, pumax, fase=None):
    # tensão mínima e máxima do dia em cada barra
    df = _tensoes(res)
    if fase:
        df = df.loc[:, df.columns.str.endswith(f".{fase}")]
    barra = df.columns.str.split(".").str[0]
    vmax = df.max().groupby(barra.values, sort=False).max()
    vmin = df.min().groupby(barra.values, sort=False).min()
    x = np.arange(len(vmax))
    viola = ((vmin < pumin) | (vmax > pumax)).values
    cor = list(np.where(viola, "tab:red", "tab:blue"))
    ax.vlines(x, vmin, vmax, colors=cor, linewidth=3)
    ax.scatter(x, vmax, color=cor, s=12, zorder=3)
    ax.scatter(x, vmin, color=cor, s=12, zorder=3)
    ax.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(vmax.index, rotation=90, fontsize=7)
    ax.legend(handles=[Patch(color='tab:blue', label='dentro do limite'),
                       Patch(color='tab:red', label='violou o limite')], fontsize=7)
    ax.set_title('Tensão mínima e máxima por barra' + (f' (fase {NOME_FASE[fase]})' if fase else ''), fontsize=9)
    ax.set_ylabel('p.u.', fontsize=8)
    ax.tick_params(axis='y', labelsize=8)
    ax.grid(alpha=0.3, axis='y')


def p_nos_violam(ax, res, pumin, pumax):
    df = _tensoes(res)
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
    if nos_viol:
        ax.legend(fontsize=6, ncol=2, loc='lower left')
    _fmt(ax, 'Nós que violam (em cor) e os demais (cinza)', 'p.u.', _T(res), legenda=False)


# ===================================================================== figuras de um cenário

def plotar(res, nome='cenário', pumin=0.93, pumax=1.05, detalhe=True, legenda_nos=False):
    # detalhe=False mostra só relatório, visão geral, tensão em detalhe e PV/storage
    # legenda_nos=True põe a legenda com todos os nós nos gráficos de tensão por fase
    relatorio(res, nome, pumin, pumax)

    # figura 1: visão geral
    fig, ax = plt.subplots(2, 3, figsize=(17, 8))
    fig.suptitle(f'{nome}: visão geral', fontsize=11)
    p_subestacao(ax[0, 0], res)
    p_balanco(ax[0, 1], res)
    p_perdas(ax[0, 2], res)
    p_tensao_fase(ax[1, 0], res, pumin, pumax)
    p_carregamento(ax[1, 1], res)
    p_soc(ax[1, 2], res)
    plt.tight_layout()
    plt.show()

    # figura 2: tensão em detalhe
    fig, ax = plt.subplots(1, 3, figsize=(18, 4.8))
    fig.suptitle(f'{nome}: tensão em detalhe', fontsize=11)
    p_box_hora(ax[0], res, pumin, pumax)
    p_barras(ax[1], res, pumin, pumax)
    p_nos_violam(ax[2], res, pumin, pumax)
    plt.tight_layout()
    plt.show()

    if detalhe:
        # figura 3: tensão em cada nó, uma fase por gráfico
        fig, ax = plt.subplots(1, 3, figsize=(18 if not legenda_nos else 21, 4.5))
        fig.suptitle(f'{nome}: tensão em cada nó por fase', fontsize=11)
        for i, f in enumerate((1, 2, 3)):
            p_tensao_nos_fase(ax[i], res, f, pumin, pumax, legenda_nos)
        plt.tight_layout()
        plt.show()

        # figura 4: extremos, reativo na subestação e perdas em %
        fig, ax = plt.subplots(1, 3, figsize=(17, 4.5))
        fig.suptitle(f'{nome}: extremos e subestação', fontsize=11)
        p_extremos(ax[0], res, pumin, pumax)
        p_reativa(ax[1], res)
        p_perdas_pct(ax[2], res)
        plt.tight_layout()
        plt.show()

        # figura 5: linhas, trafos e cargas
        fig, ax = plt.subplots(2, 2, figsize=(14, 8))
        fig.suptitle(f'{nome}: carregamento e cargas', fontsize=11)
        p_linhas(ax[0, 0], res)
        p_trafos(ax[0, 1], res)
        p_cargas(ax[1, 0], res, 'load_kW', 'kW')
        p_cargas(ax[1, 1], res, 'load_kvar', 'kvar')
        plt.tight_layout()
        plt.show()

    # figura 6: PV e storage (kW e kvar lado a lado)
    blocos = []
    if _tem(res, "pv_kW"):
        blocos.append(('PV', 'pv_kW', 'pv_kvar'))
    if _tem(res, "sto_kW"):
        blocos.append(('Storage', 'sto_kW', 'sto_kvar'))
    if blocos:
        fig, ax = plt.subplots(len(blocos), 2, figsize=(14, 4 * len(blocos)), squeeze=False)
        fig.suptitle(f'{nome}: PV e storage', fontsize=11)
        for i, (rotulo, kw, kvar) in enumerate(blocos):
            for j, (chave, un) in enumerate(((kw, 'kW'), (kvar, 'kvar'))):
                if _tem(res, chave):
                    res[chave].plot(ax=ax[i, j], linewidth=1, legend=False)
                    ax[i, j].legend(fontsize=6, ncol=4)
                _fmt(ax[i, j], f'{rotulo}: potência {"ativa" if un == "kW" else "reativa"}', un, _T(res), legenda=False)
        plt.tight_layout()
        plt.show()


# gráficos soltos (um por vez)

def _sozinho(painel, res, w=10, h=4.5, **kw):
    fig, ax = plt.subplots(figsize=(w, h))
    painel(ax, res, **kw)
    plt.tight_layout()
    plt.show()


def boxplot_tensao_hora(res, pumin=0.93, pumax=1.05):
    _sozinho(p_box_hora, res, pumin=pumin, pumax=pumax)


def plota_violacoes(res, pumin=0.93, pumax=1.05):
    _sozinho(p_nos_violam, res, pumin=pumin, pumax=pumax)


def plot_tensao_barras(res, pumin=0.93, pumax=1.05, fase=None):
    _sozinho(p_barras, res, w=12, h=4, pumin=pumin, pumax=pumax, fase=fase)


# ===================================================================== comparação entre cenários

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


def comparar(resultados, nomes=None, titulo='', base=None, pumin=0.93, pumax=1.05):
    # resultados: dicionário {'sc1': res_sc1, 'sc2': res_sc2, ...}
    nomes = [n for n in (nomes or list(resultados)) if n in resultados]
    base = base or nomes[0]
    cor = {n: plt.cm.tab10(i % 10) for i, n in enumerate(nomes)}

    # curvas por hora, uma cor por cenário
    fig, ax = plt.subplots(2, 2, figsize=(14, 8))
    fig.suptitle(titulo or 'Comparação entre cenários', fontsize=11)
    for n in nomes:
        r = resultados[n]
        h = r["sistema"].index
        ax[0, 0].plot(h, r["sistema"]["P_sub"], color=cor[n], label=n)
        ax[0, 1].plot(h, _tensoes(r).max(axis=1), color=cor[n], label=n)
        ax[1, 0].plot(h, r["linha_pu"].max(axis=1), color=cor[n], label=n)
        ax[1, 1].plot(h, r["sistema"]["perdas_kW"], color=cor[n], label=n)
    lo, hi = ax[0, 0].get_ylim()
    if lo < 0:
        ax[0, 0].axhspan(lo, 0, color='red', alpha=0.07, label='fluxo reverso')
        ax[0, 0].set_ylim(lo, hi)
    ax[0, 0].axhline(0, color='k', linewidth=0.6)
    ax[0, 1].axhline(pumax, color='r', linestyle='--', linewidth=0.8, label='limite')
    ax[1, 0].axhline(1, color='r', linestyle='--', linewidth=0.8, label='limite')
    T = _T(resultados[nomes[0]])
    _fmt(ax[0, 0], 'Potência na subestação', 'kW', T)
    _fmt(ax[0, 1], 'Maior tensão do sistema', 'p.u.', T)
    _fmt(ax[1, 0], 'Linha mais carregada', 'p.u.', T)
    _fmt(ax[1, 1], 'Perdas ativas', 'kW', T)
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
            a.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
            a.axhline(pumax, color='r', linestyle='--', linewidth=0.8)
        else:
            a.axhline(1.0, color='r', linestyle='--', linewidth=0.8)
        a.set_title(tit + ' (p.u.)', fontsize=9)
        a.tick_params(axis='y', labelsize=8)
        a.grid(alpha=0.3, axis='y')
    plt.tight_layout()
    plt.show()

    # barras
    tab = pd.DataFrame({n: _resumo(resultados[n], pumin, pumax) for n in nomes})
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
    return tab


comparar_cenarios = comparar      # nome antigo continua funcionando


def boxplot_cenarios(resultados, qual="tensoes", nomes=None, pumin=0.93, pumax=1.05):
    nomes = nomes or list(resultados)
    dados = []
    for n in nomes:
        d = resultados[n][qual].values.flatten()
        dados.append(d[~np.isnan(d)])
    fig, ax = plt.subplots(figsize=(1.2 * len(nomes) + 3, 4))
    ax.boxplot(dados)
    ax.set_xticklabels(nomes, rotation=45, fontsize=8)
    if qual == "tensoes":
        ax.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
        ax.axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    else:
        ax.axhline(1.0, color='r', linestyle='--', linewidth=0.8)
    ax.set_title(f'Comparação entre cenários: {qual}', fontsize=9)
    ax.set_ylabel('p.u.', fontsize=8)
    plt.tight_layout()
    plt.show()