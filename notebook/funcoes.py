from elements import *
from powerflow import powerflow
from metrics import resumo, imprimir_resumo, tabela_resumo
from plotting import plotar, plota_violacoes, boxplot_tensao_hora, boxplot_cenarios, plot_tensao_barras, comparar_cenarios, relatorio
from exports import salvar, carregar

import io, contextlib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display

resultados = {}     # guarda todos os cenários rodados


# def compilar():
#     # DSSText.Command = "clear"
#     # DSSText.Command = f'Compile "{PASTA}/ieee37.dss"'
#     # return DSS.ActiveCircuit
#     DSSText.Command = "clear"
#     DSSText.Command = f'Compile "{PASTA}/{cfg["circuito"]}"'
#     return DSS.ActiveCircuit
def compilar(cfg):
    DSSText.Command = "clear"
    DSSText.Command = f'Compile "{PASTA}/{cfg["circuito"]}"'
    return DSS.ActiveCircuit

def rodar(nome, graficos=True, csv=True, **mudancas):
    cfg = novo_cenario(config, nome=nome, **mudancas)
    DSSCircuit = compilar(cfg)
    if cfg["criar_curvas"]:
        criar_curvas(DSSCircuit, cfg)

    cmds = []

    if cfg["pv"]:
        cmds += pvsystem(**cfg["pv_params"])

    if cfg["storage"]:
        cmds += storage(**cfg["storage_params"])

    res = powerflow(cfg, DSSCircuit, DSSCircuit.Solution, DSSText)

    res["cfg"] = cfg
    res["dss"] = cmds
    res["resumo"] = resumo(res, cfg)
    imprimir_resumo(res["resumo"], nome)

    if graficos:
        plotar(res, cfg)

    if csv:
        salvar(res, cfg)

    resultados[nome] = res
    return res
    
    # res = powerflow(cfg, DSSCircuit, DSSCircuit.Solution, DSSText)
    # res["cfg"] = cfg
    # res["resumo"] = resumo(res, cfg)

    # imprimir_resumo(res["resumo"], nome)
    # if graficos:
    #     plotar(res, cfg)
    # if csv:
    #     salvar(res, cfg)
    # resultados[nome] = res
    # return res

def gerar_dispatch(r, descarga=0.875, hora_ini=18, hora_fim=23):
    rev = (-r["sistema"]["P_sub"]).clip(lower=0)
    c = [round(-rev[h] / rev.max(), 3) if rev[h] > 0 else 0.0 for h in range(24)]
    for h in range(hora_ini, hora_fim + 1):
        c[h] = descarga
    print(f"New LoadShape.dispatch_shape npts=24 interval=1 mult={lst(c)}")
    return c

def demanda_pico(cfg):
    # soma dos kW nominais de todas as cargas (sem curva)
    c = compilar(cfg)
    soma = 0
    i = c.Loads.First
    while i:
        soma += c.Loads.kW
        i = c.Loads.Next
    return soma


def formatar_ax(ax, titulo, ylabel, T):
    ax.set_title(titulo, fontsize=9)
    ax.set_xlabel('hora', fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    ax.set_xticks(range(0, T, 3))
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.3)


def varredura_pv(fatores, nome='Varredura PV (1ª violação)', **alt):
    # sobe o PV de todas as barras ao mesmo tempo e para na primeira rodada com violação.
    # só essa última rodada fica guardada em resultados
    base = novo_cenario(config, pv=True, storage=False, ilhamento=False, loadmult=1, **alt)
    pico = demanda_pico(base) * base["loadmult"]
    n_pv = len(base["pv_params"]["nome"])
    violou = False
    for f in fatores:
        pv_params = {**alt.get("pv_params", {}),
                     "pmpp": base["pv_params"]["pmpp"] * f,
                     "kva":  base["pv_params"]["kva"] * f}
        mudancas = {**alt, "pv": True, "storage": False, "ilhamento": False,
                    "loadmult": 1, "pv_params": pv_params}
        with contextlib.redirect_stdout(io.StringIO()):     # esconde o resumo de cada rodada
            res = rodar(nome, graficos=False, csv=False, **mudancas)
        r = res['resumo']
        violou = (r['nós-hora com sobretensão'] > 0 or r['linhas sobrecarregadas'] > 0
                  or r['trafos sobrecarregados'] > 0)
        if violou:
            break
    cfg = res["cfg"]
    instalado = cfg["pv_params"]["pmpp"] * n_pv
    if violou:
        print(f"Primeira violação com pmpp = {cfg['pv_params']['pmpp']:.0f} kW por PV "
              f"({instalado:.0f} kW instalados, {100*instalado/pico:.0f}% da demanda de pico)")
    else:
        print('Nenhuma violação de sobretensão ou sobrecarga nos valores testados, aumente a lista de fatores')
    tab = pd.DataFrame([{
        'pmpp por PV (kW)'          : cfg["pv_params"]["pmpp"],
        'PV instalado (kW)'         : instalado,
        'PV / demanda de pico (%)'  : 100 * instalado / pico,
        'V máx (pu)'                : r['V máx (pu)'],
        'nós-hora com sobretensão'  : r['nós-hora com sobretensão'],
        'linhas sobrecarregadas'    : r['linhas sobrecarregadas'],
        'trafos sobrecarregados'    : r['trafos sobrecarregados'],
        'fluxo reverso máx (kW)'    : r['fluxo reverso máx (kW)'],
    }])
    display(tab.round(3))
    imprimir_resumo(r, nome)
    plotar(res, cfg)
   # plota_violacoes(res, cfg)
    return tab


def comparar(nomes, titulo=''):
    nomes = [n for n in nomes if n in resultados]
    tab = pd.DataFrame({n: resultados[n]['resumo'] for n in nomes})
    display(tab.round(2))
    pumax = resultados[nomes[0]]["cfg"]["pumax"]
    fig, ax = plt.subplots(2, 2, figsize=(14, 8))
    fig.suptitle(titulo, fontsize=11)
    for n in nomes:
        res = resultados[n]
        h = np.arange(len(res['sistema']))
        ax[0, 0].plot(h, res['sistema']['P_sub'], label=n)
        ax[0, 1].plot(h, res['tensoes'].max(axis=1), label=n)
        ax[1, 0].plot(h, res['linha_pu'].max(axis=1), label=n)
        ax[1, 1].plot(h, res['sistema']['perdas_kW'], label=n)
    ax[0, 0].axhline(0, color='k', linewidth=0.6)
    ax[0, 1].axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    ax[1, 0].axhline(1, color='r', linestyle='--', linewidth=0.8)
    T = len(h)
    formatar_ax(ax[0, 0], 'Potência na subestação (negativo = fluxo reverso)', 'kW', T)
    formatar_ax(ax[0, 1], 'Maior tensão do sistema', 'p.u.', T)
    formatar_ax(ax[1, 0], 'Linha mais carregada', 'p.u.', T)
    formatar_ax(ax[1, 1], 'Perdas ativas', 'kW', T)
    ax[0, 0].legend(fontsize=7)
    plt.tight_layout()
    plt.show()

    cols = ['fluxo reverso máx (kW)', 'nós-hora com sobretensão', 'perdas (% da carga)', 'carreg. máx linha (pu)']
    fig, ax = plt.subplots(1, 4, figsize=(16, 3.8))
    for a, c in zip(ax, cols):
        tab.loc[c].astype(float).plot.bar(ax=a, color='tab:blue')
        a.set_title(c, fontsize=9); a.tick_params(labelsize=8); a.grid(alpha=0.3, axis='y')
    plt.tight_layout()
    plt.show()


def dimensionar_storage(fatores, nome="dim_pv", descarga=0.875, hora_ini=18, hora_fim=23, **alt):
    # 1. sobe o PV até a primeira violação
    varredura_pv(fatores, nome=nome, **alt)
    res = resultados[nome]
    cfg = res["cfg"]

    # 2. fluxo reverso desse PV, sem storage
    rev = (-res["sistema"]["P_sub"]).clip(lower=0)
    kW, kWh = rev.max(), rev.sum()
    n = len(config["storage_params"]["nome"])
    reserva = cfg["storage_params"]["reserve"]

    print(f"\nPV usado: pmpp {cfg['pv_params']['pmpp']:.0f} kW e kva {cfg['pv_params']['kva']:.0f} por PV")
    print(f"kWrated total (pico do fluxo reverso): {kW:.0f} kW")
    print(f"kWhrated total (energia do fluxo reverso): {kWh:.0f} kWh")
    print(f"Distribuído em {n} baterias: {kW/n:.0f} kW e {kWh/n:.0f} kWh cada")
    print(f"Com reserva de {reserva}%, pra absorver tudo o kWhrated teria que ser {kWh/(1-reserva/100):.0f} kWh no total")

    # 3. curva do storage
    print("\nCurva pro loadshapes.dss:")
    curva = gerar_dispatch(res, descarga, hora_ini, hora_fim)
    print("\nChamada do notebook:")
    print(f'rodar("sim6", pv=True, pv_params={{"pmpp": {cfg["pv_params"]["pmpp"]:.0f}, "kva": {cfg["pv_params"]["kva"]:.0f}}}, '
          f'storage=True, storage_params={{"kWrated": {kW/n:.0f}, "kWhrated": {kWh/n:.0f}}}, '
          f'curvas={{"dispatch": {curva}}})')
    return curva


def achar_pmpp(lo=1, hi=4, tol=0.01, **alt):
# lo e hi são fatores sobre o pmpp do config; devolve o menor fator com sobrecarga

    def sobrecarga(f):
        pv = {"pmpp": config["pv_params"]["pmpp"] * f, "kva": config["pv_params"]["kva"] * f}
        with contextlib.redirect_stdout(io.StringIO()):
            r = rodar("busca", graficos=False, csv=False, pv=True, pv_params=pv, **alt)["resumo"]
        return r['linhas sobrecarregadas'] > 0 or r['trafos sobrecarregados'] > 0
    while hi - lo > tol:
        meio = (lo + hi) / 2
        if sobrecarga(meio):
            hi = meio
        else:
            lo = meio
    return hi