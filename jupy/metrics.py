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
