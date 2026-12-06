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
