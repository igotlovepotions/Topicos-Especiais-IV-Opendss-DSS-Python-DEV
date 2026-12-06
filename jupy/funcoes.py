from elements import *
from powerflow import powerflow
from metrics import resumo, imprimir_resumo, tabela_resumo
from plotting import plotar, plota_violacoes, boxplot_tensao_hora, boxplot_cenarios
from exports import salvar, carregar

resultados = {}     # guarda todos os cenários rodados


def compilar():
    DSSText.Command = "clear"
    DSSText.Command = f'Compile "{PASTA}/ieee37.dss"'
    return DSS.ActiveCircuit


def rodar(nome, graficos=True, csv=True, **mudancas):
    # exemplo: rodar("sim3", pv=True, pv_params=PV_ALTO)
    cfg = novo_cenario(config, nome=nome, **mudancas)

    DSSCircuit = compilar()
    criar_curvas(DSSCircuit, cfg)
    if cfg["pv"]:
        pvsystem(**cfg["pv_params"])
    if cfg["storage"]:
        storage(**cfg["storage_params"])

    res = powerflow(cfg, DSSCircuit, DSSCircuit.Solution, DSSText)
    res["cfg"] = cfg
    res["resumo"] = resumo(res, cfg)

    imprimir_resumo(res["resumo"], nome)
    if graficos:
        plotar(res, cfg)
    if csv:
        salvar(res, cfg)
    resultados[nome] = res
    return res
