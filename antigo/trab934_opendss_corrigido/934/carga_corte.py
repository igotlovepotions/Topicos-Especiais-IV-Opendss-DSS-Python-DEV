"""
Parte III - Corte de carga para aumento do tempo de sobrevivencia da microrrede.
Roda o ilhamento hora a hora; quando a tensao minima da ilha cai abaixo de
V_LIM, derruba a carga de MENOR prioridade ainda ativa e continua.
Requer: pip install dss   (pacote oficial OpenDSS para Python)
"""
from dss import DSS

DIR = r"D:\projetos\opendss\trab\934"

# prioridade de corte: primeiro as menores/residenciais, por ultimo as criticas
PRIORIDADE = ["S736b", "S741c", "S732c", "S734c", "S735c",
              "S733a", "S740c", "S738a", "S737a"]

# barras da ilha (lado 708 do L17)
ILHA = {"708","732","733","734","737","738","710","735","736","711","740","741"}

LOAD_SHAPE = [0.55,0.50,0.48,0.47,0.50,0.58,0.70,0.80,0.85,0.90,0.95,1.00,
              0.95,0.92,0.90,0.93,1.00,1.00,0.95,0.90,0.85,0.80,0.70,0.60]
IRRAD = [0,0,0,0,0,0,.10,.30,.50,.70,.85,.95,1.0,.95,.85,.60,.35,.10,0,0,0,0,0]

V_LIM = 0.93          # pu - criterio de subtensao
CENARIOS = [
    {"nome": "ilha_pv100_bess100", "pv": 1.0, "stored": 100},
    {"nome": "ilha_pv100_bess50",  "pv": 1.0, "stored": 50},
    {"nome": "ilha_pv100_sem_bess","pv": 1.0, "stored": None},
    {"nome": "ilha_pv50_bess100",  "pv": 0.5, "stored": 100},
]

def tensao_min_ilha(dss):
    vmin, vbus = 9e9, ""
    for i in range(dss.ActiveCircuit.NumBuses):
        b = dss.ActiveCircuit.Buses
        if b.Name.split(".")[0] not in ILHA:
            continue
        v = [abs(x) for x in b.puVmagAngle[::2]] if b.puVmagAngle else []
        if v and min(v) < vmin:
            vmin, vbus = min(v), b.Name
    return vmin, vbus

for cen in CENARIOS:
    dss = DSS
    dss.Text.Command = "ClearAll"
    dss.Start(0)
    dss.Text.Command = f"Set DataPath={DIR}"
    dss.Text.Command = "Compile ilhamento.dss"
    dss.Text.Command = f"Set GeneratorsMult={cen['pv']}"
    if cen["stored"] is None:
        dss.Text.Command = "Disable Storage.BESS_ILHA"
    else:
        dss.Text.Command = f"Storage.BESS_ILHA.%stored={cen['stored']}"
    dss.Text.Command = "Set mode=snap"
    dss.Text.Command = "Open Line.L17 Term=1"

    ativas = set(PRIORIDADE)
    relatorio, sobreviveu = [], True
    for h in range(24):
        dss.Text.Command = f"Set Loadmult={LOAD_SHAPE[h]}"
        dss.Text.Command = f"PVSystem.PV_3.irrad={IRRAD[h]}"
        dss.Text.Command = "Solve"
        vmin, vbus = tensao_min_ilha(dss)
        soc = dss.ActiveCircuit.Storages.SOC if dss.ActiveCircuit.Storages else 100
        relatorio.append((h, round(vmin,3), vbus, soc))
        if vmin < V_LIM:
            corte = next((c for c in PRIORIDADE if c in ativas), None)
            if corte:
                dss.Text.Command = f"Load.S{corte}.kw=0"
                ativas.discard(corte)
                relatorio.append((h, "CORTOU", corte))
            else:
                sobreviveu = False
                break

    print(f"\n=== [{cen['nome']}] sobreviveu as 24h: {sobreviveu} | "
          f"cargas cortadas: {len(PRIORIDADE)-len(ativas)} ===")
    for r in relatorio:
        print(r)
