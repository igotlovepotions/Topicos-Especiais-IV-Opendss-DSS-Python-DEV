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
