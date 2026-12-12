import copy
import dss

# PASTA = r"C:\Users\amy\Desktop\37Bus\stand"      # pasta onde está o ieee37.dss
PASTA = r"C:\Users\brun\Desktop\37Bus\standbrun"      # pasta onde está o ieee37.dss

DSS = dss.DSS
DSSText = DSS.Text

barras_pv = ["728.1.2.3", "733.1.2.3", "737.1.2.3", "740.1.2.3","718.1.2.3", "720.1.2.3", "722.1.2.3", "742.1.2.3"]

config = {
    "circuito": "ieee37.dss",
    "nome": "base",
    "simulation_time": 24,
    "loadmult": 1,
    "pumin": 0.93,
    "pumax": 1.05,
    "pv": False,
    "pv_params": {
        "nome": ["pv_1", "pv_2", "pv_3", "pv_4", "pv_5", "pv_6", "pv_7", "pv_8"],
        "phases": 3,
        "bus1": barras_pv,
        "pmpp": 307.125,
        "kva": 340,
        "kv": 4.8,
        "conn": "delta",
    },
    "storage": False,
    "storage_params": {
        "nome": ["sto_1", "sto_2", "sto_3", "sto_4", "sto_5", "sto_6", "sto_7", "sto_8"],
        "phases": 3,
        "bus1": barras_pv,
        "kv": 4.8,
        "conn": "delta",
        "kWrated": 150,
        "kWhrated": 600,
        "stored": 20,
        "reserve": 20,
    },
    "ilhamento": False,
    "linhailha": "L27",
    "kv_ilha": 4.8,
    "hora_ilha": 17,
    "n_corte": 0,
    "cargas_ilha": [("S736b", 42), ("S741c", 42), ("S732c", 42), ("S734c", 42), ("S735c", 85),("S733a", 85), ("S740c", 85), ("S738a", 126), ("S737a", 140)],
    "criar_curvas": True,
    "curvas": {
        "irrad": [0, 0, 0, 0, 0, 0, .1, .2, .3, .5, .8, .9, 1.0, 1.0, .99, .9, .7, .4, .1, 0, 0, 0, 0, 0],
        "temp": [25, 25, 25, 25, 25, 25, 25, 25, 35, 40, 45, 50, 60, 60, 55, 40, 35, 30, 25, 25, 25, 25, 25, 25],
        "dispatch": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -0.650, -0.850, -1, -0.97, -0.977, -0.93, -0.496, 0, 0.75, 0.875, 0.875, 0.875, 0.875, 0.875],
        "carga_resd": [0.45, 0.40, 0.37, 0.35, 0.35, 0.40, 0.55, 0.65, 0.60, 0.50, 0.45, 0.45, 0.50, 0.48, 0.45, 0.45, 0.50, 0.65, 0.85, 0.95, 1.00, 0.95, 0.80, 0.60],
        "carga_ind": [0.30, 0.28, 0.27, 0.27, 0.30, 0.35, 0.50, 0.70, 0.88, 0.95, 1.00, 1.00, 0.90, 0.95, 1.00, 0.98, 0.92, 0.80, 0.65, 0.50, 0.42, 0.38, 0.34, 0.32],
        "cargas_ind": ['s701b', 's701c', 's718a', 's728', 's737a', 's738a'],
        "effic": {"x": [.1, .2, .4, 1], "y": [0.86, .9, .93, .97]},
        "pvt": {"x": [0, 25, 75, 100], "y": [1.2, 1, .8, .6]},
    },
}

def novo_cenario(base, **mudancas):
    cfg = copy.deepcopy(base)
    for k, v in mudancas.items():
        if k in cfg["curvas"]:
            cfg["curvas"][k] = v
        elif isinstance(v, dict) and isinstance(cfg.get(k), dict):
            cfg[k].update(v)
        else:
            cfg[k] = v
    return cfg

def lst(x):
    return "[" + " ".join(str(i) for i in x) + "]"


def get_element_names(DSSCircuit, show=False):
    def limpa(lista):
        return [n for n in lista if n.upper() != "NONE"]

    nomes = {
        "loads":    limpa(DSSCircuit.Loads.AllNames),
        "buses":    limpa(DSSCircuit.AllBusNames),
        "trafos":   [n for n in limpa(DSSCircuit.Transformers.AllNames) if 'reg' not in n.lower()],
        "lines":    limpa(DSSCircuit.Lines.AllNames),
        "pvs":      limpa(DSSCircuit.PVSystems.AllNames),
        "storages": limpa(DSSCircuit.Storages.AllNames),
    }
    if show:
        for k, v in nomes.items():
            print('N', k, ':', len(v), v)
    return nomes

def criar_curvas(DSSCircuit, cfg):
    c = cfg["curvas"]
    DSSText.Command = f'New XYcurve.PvsT npts={len(c["pvt"]["x"])} xarray={lst(c["pvt"]["x"])} yarray={lst(c["pvt"]["y"])}'
    DSSText.Command = f'New XYcurve.Effic npts={len(c["effic"]["x"])} xarray={lst(c["effic"]["x"])} yarray={lst(c["effic"]["y"])}'
    DSSText.Command = f'New loadshape.Irrad npts=24 interval=1 mult={lst(c["irrad"])}'
    DSSText.Command = f'New Tshape.Temp npts=24 interval=1 temp={lst(c["temp"])}'
    DSSText.Command = f'New LoadShape.dispatch_shape npts=24 interval=1 mult={lst(c["dispatch"])}'
    DSSText.Command = f'New LoadShape.resd_loadshape npts=24 interval=1 mult={lst(c["carga_resd"])}'
    DSSText.Command = f'New LoadShape.ind_loadshape npts=24 interval=1 mult={lst(c["carga_ind"])}'

    for load in DSSCircuit.Loads.AllNames:
        DSSCircuit.SetActiveElement('load.%s' % load)
        if load.lower() in c["cargas_ind"]:
            DSSCircuit.ActiveElement.Properties('daily').Val = 'ind_loadshape'
        else:
            DSSCircuit.ActiveElement.Properties('daily').Val = 'resd_loadshape'


def pvsystem(nome, phases, bus1, pmpp, kva, kv, conn):
    if isinstance(nome, str): nome = [nome]
    if isinstance(bus1, str): bus1 = [bus1]
    cmds = []
    for n, b in zip(nome, bus1):
        cmd = (f"New PVSystem.{n} phases={phases} bus1={b} kv={kv} conn={conn} "
               f"irrad=1.0 pmpp={pmpp} kva={kva} temperature=25 pf=1 "
               f"%cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT "
               f"Daily=Irrad Tdaily=Temp")
        DSSText.Command = cmd
        cmds.append(cmd)
    return cmds


def storage(nome, phases, bus1, kv, conn, kWrated, kWhrated, stored, reserve):
    if isinstance(nome, str): nome = [nome]
    if isinstance(bus1, str): bus1 = [bus1]
    cmds = []
    for n, b in zip(nome, bus1):
        cmd = (f"New Storage.{n} phases={phases} bus1={b} kv={kv} conn={conn} "
               f"kWrated={kWrated} kWhrated={kWhrated} %stored={stored} %reserve={reserve} "
               f"effcurve=Effic dispmode=follow daily=dispatch_shape pf=1")
        DSSText.Command = cmd
        cmds.append(cmd)
    return cmds

def ilhamento(linhailha, cargas_ilha, n_corte, nomes_sto, nomes_pv):
    DSSText.Command = f"Open Line.{linhailha} Term=1"

    for nome, kw in cargas_ilha[:n_corte]:
        DSSText.Command = f"Edit Load.{nome} enabled=no"

    der = ", ".join([f"Storage.{n}" for n in nomes_sto] +
                    [f"PVSystem.{n}" for n in nomes_pv])
    if der:
        DSSText.Command = f"New InvControl.StoCtrl DERList=[{der}] mode=GFM"
    for n in nomes_sto:
        DSSText.Command = f"Edit Storage.{n} State=Discharging ControlMode=GFM"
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



import numpy as np
import pandas as pd
from elements import get_element_names, ilhamento


def powerflow(cfg, DSSCircuit, DSSSolution, DSSText):
    T = cfg["simulation_time"]
    pumin = cfg["pumin"]
    pumax = cfg["pumax"]

    n = get_element_names(DSSCircuit)
    Loadnames, Linenames, Pvnames = n["loads"], n["lines"], n["pvs"]
    Storagenames, onlytrafo = n["storages"], n["trafos"]

    DSSText.Command = f'set normvminpu={pumin}'
    DSSText.Command = f'set normvmaxpu={pumax}'
    DSSText.Command = f'set loadmult = {cfg["loadmult"]}'

    # run power flow
    DSSText.Command = 'reset'
    DSSText.Command = 'set controlmode=static'
    DSSText.Command = 'set mode=daily'
    DSSText.Command = 'set stepsize=1h'
    DSSText.Command = 'set number=1'
    DSSText.Command = 'set maxcontroliter=100'      # nova deu um negoico estranho de maxcontroliter sem, ainda testar mais mas aparentemente funcioona agora 

    Total_Act_Power    = np.zeros(T)
    Total_React_Power  = np.zeros(T)
    Total_Act_Losses   = np.zeros(T)
    Total_React_Losses = np.zeros(T)

    busVpuA = [None] * T
    busVpuB = [None] * T
    busVpuC = [None] * T

    Trafo_Max_Amp = np.zeros((len(onlytrafo)    ,T))
    Load_kW       = np.zeros((len(Loadnames)    ,T))
    Load_kvar     = np.zeros((len(Loadnames)    ,T))
    Line_Max_Amp  = np.zeros((len(Linenames)    ,T))
    PV_kW         = np.zeros((len(Pvnames)      ,T))
    PV_kvar       = np.zeros((len(Pvnames)      ,T))
    Storage_kW    = np.zeros((len(Storagenames) ,T))
    Storage_kvar  = np.zeros((len(Storagenames) ,T))

    def corrente_maxima(elem):
        ncond = elem.NumConductors
        return max(elem.CurrentsMagAng[0:2*ncond:2])

    # rodar fluxo de potencia pelo tempo indicado pela config
    for h in range(T):
        if cfg["ilhamento"] and h == cfg["hora_ilha"]:
            ilhamento(cfg["linhailha"], cfg["cargas_ilha"], cfg["n_corte"],
                      cfg["storage_params"]["nome"] if cfg["storage"] else [],
                      cfg["pv_params"]["nome"] if cfg["pv"] else [])

        try:
             DSSSolution.Solve()
        except Exception as e:
            print(f"Hora {h}: {e}")

        Total_Act_Power[h]    = DSSCircuit.TotalPower[0]
        Total_React_Power[h]  = DSSCircuit.TotalPower[1]
        Total_Act_Losses[h]   = DSSCircuit.Losses[0] / 1000
        Total_React_Losses[h] = DSSCircuit.Losses[1] / 1000

        busVpuA[h] = DSSCircuit.AllNodeVmagPUByPhase(1)
        busVpuB[h] = DSSCircuit.AllNodeVmagPUByPhase(2)
        busVpuC[h] = DSSCircuit.AllNodeVmagPUByPhase(3)

        for i, t in enumerate(onlytrafo):
            DSSCircuit.SetActiveElement('Transformer.%s' % t)
            Trafo_Max_Amp[i, h] = corrente_maxima(DSSCircuit.ActiveElement)

        for i, l in enumerate(Loadnames):
            DSSCircuit.SetActiveElement('Load.%s' % l)
            Load_kW[i, h] = DSSCircuit.ActiveElement.TotalPowers[0]
            Load_kvar[i, h] = DSSCircuit.ActiveElement.TotalPowers[1]
        for i, l in enumerate(Linenames):
            DSSCircuit.SetActiveElement('Line.%s' % l)
            Line_Max_Amp[i, h] = corrente_maxima(DSSCircuit.ActiveElement)

        for i, p in enumerate(Pvnames):
            DSSCircuit.SetActiveElement('PVSystem.%s' % p)
            PV_kW[i, h] = DSSCircuit.ActiveElement.TotalPowers[0]
            PV_kvar[i, h] = DSSCircuit.ActiveElement.TotalPowers[1]

        for i, s in enumerate(Storagenames):
            DSSCircuit.SetActiveElement('Storage.%s' % s)
            Storage_kW[i, h] = DSSCircuit.ActiveElement.TotalPowers[0]
            Storage_kvar[i, h] = DSSCircuit.ActiveElement.TotalPowers[1]

    # tensoes: uma linha por hora, uma coluna por nó
    dfs = []
    for fase, bus in zip((1, 2, 3), (busVpuA, busVpuB, busVpuC)):
        dfs.append(pd.DataFrame(np.vstack(bus), columns=DSSCircuit.AllNodeNamesByPhase(fase)))
    tensoes = pd.concat(dfs, axis=1)
    tensoes = tensoes.loc[:, ~tensoes.columns.str.lower().str.startswith('reg')]
    tensoes = tensoes.replace(0, np.nan)

    # carregamento em pu (corrente / NormalAmps)
    amp_linha = []
    for l in Linenames:
        DSSCircuit.SetActiveElement('Line.%s' % l)
        amp_linha.append(DSSCircuit.ActiveElement.NormalAmps)
    amp_trafo = []
    for t in onlytrafo:
        DSSCircuit.SetActiveElement('Transformer.%s' % t)
        amp_trafo.append(DSSCircuit.ActiveElement.NormalAmps)

    # sinais: P_sub positivo = subestação entregando, negativo = fluxo reverso
    sistema = pd.DataFrame({
        "P_sub": -Total_Act_Power,
        "Q_sub": -Total_React_Power,
        "perdas_kW": Total_Act_Losses,
        "perdas_kvar": Total_React_Losses,
        "carga_kW": Load_kW.sum(axis=0),
        "carga_kvar": Load_kvar.sum(axis=0),
        "pv_kW": -PV_kW.sum(axis=0),
        "pv_kvar": -PV_kvar.sum(axis=0),
        "sto_kW": -Storage_kW.sum(axis=0),      # positivo = descarregando
        "sto_kvar": -Storage_kvar.sum(axis=0),
    })

    res = {
        "tensoes":  tensoes,
        "linha_pu": pd.DataFrame(Line_Max_Amp.T / np.array(amp_linha), columns=Linenames),
        "trafo_pu": pd.DataFrame(Trafo_Max_Amp.T / np.array(amp_trafo), columns=onlytrafo),
        "sistema":  sistema,
        "load_kW":  pd.DataFrame(Load_kW.T, columns=Loadnames),
        "load_kvar":pd.DataFrame(Load_kvar.T, columns=Loadnames),
        "pv_kW":    pd.DataFrame(-PV_kW.T, columns=Pvnames),
        "pv_kvar":  pd.DataFrame(-PV_kvar.T, columns=Pvnames),
        "sto_kW":   pd.DataFrame(-Storage_kW.T, columns=Storagenames),
        "sto_kvar": pd.DataFrame(-Storage_kvar.T, columns=Storagenames),
    }

    if cfg.get("verbose"):
        viol = (tensoes < pumin) | (tensoes > pumax)
        for h in viol.index:
            nos = list(viol.columns[viol.loc[h]])
            if nos:
                print(f"Hora {h}: violacao de tensao nos nos {', '.join(nos)}")

    return res
import pandas as pd


def resumo(res, cfg):
    v = res["tensoes"]
    s = res["sistema"]
    linha = res["linha_pu"]
    trafo = res["trafo_pu"]
    P = s["P_sub"]
    carga = s["carga_kW"].sum()

    return {
        'V máx (pu)'                : v.max().max(),
        'V mín (pu)'                : v.min().min(),
        'nós-hora com sobretensão'  : int((v > cfg["pumax"]).values.sum()),
        'nós-hora com subtensão'    : int((v < cfg["pumin"]).values.sum()),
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


def imprimir_resumo(r, nome):
    print('=' * 50)
    print(f'RESUMO: {nome}')
    print('=' * 50)
    for k, v in r.items():
        print(f'{k:30s} {v:12.3f}')
    print()


def tabela_resumo(resultados):
    # uma linha por cenário, uma coluna por métrica
    return pd.DataFrame({nome: r["resumo"] for nome, r in resultados.items()}).T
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


    import os
import json
import pandas as pd
from metrics import resumo

CHAVES = ["tensoes", "linha_pu", "trafo_pu", "sistema", "load_kW", "load_kvar", "pv_kW", "pv_kvar", "sto_kW", "sto_kvar"]


def salvar(res, cfg, pasta="resultados"):
    # uma pasta por cenário
    destino = os.path.join(pasta, cfg["nome"])
    os.makedirs(destino, exist_ok=True)
    for k in CHAVES:
        res[k].to_csv(os.path.join(destino, k + ".csv"))
    pd.Series(res["resumo"]).to_csv(os.path.join(destino, "resumo.csv"), header=False)
    with open(os.path.join(destino, "config.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, default=float)


def carregar(pasta="resultados"):
    # lê de volta todos os cenários salvos
    out = {}
    for nome in os.listdir(pasta):
        d = os.path.join(pasta, nome)
        if not os.path.isdir(d):
            continue
        r = {k: pd.read_csv(os.path.join(d, k + ".csv"), index_col=0) for k in CHAVES}
        with open(os.path.join(d, "config.json"), encoding="utf-8") as f:
            r["cfg"] = json.load(f)
        r["resumo"] = resumo(r, r["cfg"])
        out[nome] = r
    return out
