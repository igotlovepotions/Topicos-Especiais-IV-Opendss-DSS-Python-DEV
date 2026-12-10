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
