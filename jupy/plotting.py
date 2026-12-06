import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def formatar(titulo, ylabel, cfg):
    plt.title(titulo)
    plt.legend(fontsize=6, loc="upper left")
    plt.yticks(fontsize=8)
    plt.xlabel("hour", fontsize=8)
    plt.ylabel(ylabel, fontsize=8)
    plt.xticks(range(0, cfg["simulation_time"] + 1, 1), fontsize=8)


def plotar(res, cfg):
    s = res["sistema"]
    perda_ativa = abs(s["perdas_kW"].sum() / s["P_sub"].sum()) * 100
    perda_reativa = abs(s["perdas_kvar"].sum() / s["Q_sub"].sum()) * 100

    fig, ax = plt.subplots(figsize=(4, 3))
    barras = ax.bar(['Ativa', 'Reativa'], [perda_ativa, perda_reativa])
    ax.bar_label(barras, fmt='%.2f%%', fontsize=8)
    ax.set_title('Perdas em % da energia entregue', fontsize=9)
    ax.set_ylabel('%', fontsize=8)
    ax.tick_params(labelsize=8)
    plt.tight_layout()
    plt.show()

    # load power
    fig, ax = plt.subplots(figsize=(6, 4))
    res["load_kW"].plot(ax=ax, linewidth=0.8, legend=False)
    ax.set_title('Load active power', fontsize=9)
    ax.set_ylabel('kW', fontsize=8)
    ax.set_xlabel('hour', fontsize=8)
    ax.set_xticks(range(0, cfg["simulation_time"] + 1, 3))
    ax.tick_params(labelsize=8)
    plt.tight_layout()
    plt.show()

    fig, ax = plt.subplots(figsize=(6, 4))
    res["load_kvar"].plot(ax=ax, linewidth=0.8, legend=False)
    ax.set_title('Load reactive power', fontsize=9)
    ax.set_ylabel('kvar', fontsize=8)
    ax.set_xlabel('hour', fontsize=8)
    ax.set_xticks(range(0, cfg["simulation_time"] + 1, 3))
    ax.tick_params(labelsize=8)
    plt.tight_layout()
    plt.show()

    # pv power
    # if cfg["pv"]:
    #     res[" pv_kW"].plot(figsize=(6, 3))
    #     formatar('PV System Outputs', 'kW', cfg)
    #     res["pv_kvar"].plot(figsize=(6, 3))
    #     formatar('PV System Outputs', 'kvar', cfg)
    #     plt.show()
    # # storage power
    # if cfg["storage"]:
    #     res["sto_kW"].plot(figsize=(6, 3))
    #     formatar('Storage System Outputs', 'kW', cfg)
    #     plt.show()
    #     res["sto_kvar"].plot(figsize=(6, 3))
    #     formatar('Storage System Outputs', 'kvar', cfg)
    #     plt.show()

    if cfg["pv"]:
        fig, axes = plt.subplots(1, 2, figsize=(12, 6))
        res["pv_kW"].plot(ax=axes[0], linewidth=0.8)
        axes[0].set_title('PV active power', fontsize=9)
        axes[0].set_ylabel('kW', fontsize=8)
        axes[0].set_xlabel('hour', fontsize=8)
        axes[0].set_xticks(range(0, cfg["simulation_time"] + 1, 3))
        axes[0].tick_params(labelsize=8)
        res["pv_kvar"].plot(ax=axes[1], linewidth=0.8)
        axes[1].set_title('PV reactive power', fontsize=9)
        axes[1].set_ylabel('kvar', fontsize=8)
        axes[1].set_xlabel('hour', fontsize=8)
        axes[1].set_xticks(range(0, cfg["simulation_time"] + 1, 3))
        axes[1].tick_params(labelsize=8)

    if cfg["storage"]:
        fig, axes = plt.subplots(1, 2, figsize=(12, 6))
        res["sto_kW"].plot(ax=axes[0], linewidth=0.8)
        axes[0].set_title('Storage active power', fontsize=9)
        axes[0].set_ylabel('kW', fontsize=8)
        axes[0].set_xlabel('hour', fontsize=8)
        axes[0].set_xticks(range(0, cfg["simulation_time"] + 1, 3))
        axes[0].tick_params(labelsize=8)
        res["sto_kvar"].plot(ax=axes[1], linewidth=0.8)
        axes[1].set_title('Storage reactive power', fontsize=9)
        axes[1].set_ylabel('kvar', fontsize=8)
        axes[1].set_xlabel('hour', fontsize=8)
        axes[1].set_xticks(range(0, cfg["simulation_time"] + 1, 3))
        axes[1].tick_params(labelsize=8)

        fig, axes = plt.subplots(2, 1, figsize=(10, 6))
    # if cfg["pv"]:
        
    #     fig, axes = plt.subplots(2, 1, figsize=(10, 6))

    #     res[" pv_kW"].plot(ax=axes[0])
    #     axes[0].set_title("PV Active Power (kW)")

    #     res["pv_kvar"].plot(ax=axes[1])
    #     axes[1].set_title("PV Reactive Power (kvar)")

    #     plt.tight_layout()
    #     plt.show()




    # transformer e line amps
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    res["trafo_pu"].plot(ax=axes[0], linewidth=0.8)
    axes[0].set_title('Transformer maximum amps loading', fontsize=9)
    axes[0].legend(fontsize=7, loc='best')
    res["linha_pu"].plot(ax=axes[1], linewidth=0.8, legend=False)
    axes[1].axhline(1.0, color='r', linestyle='--', linewidth=0.8)
    axes[1].set_title('Line amps loading', fontsize=9)
    for ax in axes:
        ax.set_xlabel('hour', fontsize=8)
        ax.set_ylabel('p.u.', fontsize=8)
        ax.set_xticks(range(0, cfg["simulation_time"] + 1, 3))
        ax.tick_params(labelsize=8)
    plt.tight_layout()
    plt.show()

    # substation
    plt.figure(figsize=(15, 4))
    plt.suptitle('Power at the substation')
    for i, (col, titulo, un) in enumerate([("P_sub", 'Circuit active power', 'kW'),
                                           ("Q_sub", 'Circuit reactive power', 'kvar')]):
        plt.subplot(1, 3, i + 1)
        plt.plot(s[col])
        plt.title(titulo, fontsize=9)
        plt.xlabel("hour", fontsize=8)
        plt.ylabel(un, fontsize=8)
        plt.xticks(range(0, cfg["simulation_time"] + 1, 3), fontsize=8)
    plt.subplot(1, 3, 3)
    plt.plot(abs(s["perdas_kW"] / s["P_sub"]) * 100)
    plt.title('Circuit total active losses', fontsize=9)
    plt.xlabel("hour", fontsize=8)
    plt.ylabel("%", fontsize=8)
    plt.xticks(range(0, cfg["simulation_time"] + 1, 3), fontsize=8)
    plt.show()


def plota_violacoes(res, cfg):
    df = res["tensoes"]
    pumin, pumax = cfg["pumin"], cfg["pumax"]

    viola = (df < pumin) | (df > pumax)
    nos_viol = list(viola.columns[viola.any()])
    nos_ok = [c for c in df.columns if c not in nos_viol]

    fig, ax = plt.subplots(figsize=(10, 5))
    for c in nos_ok:
        ax.plot(df.index, df[c], color='lightgray', linewidth=0.7)

    cmap = plt.cm.tab20
    for i, c in enumerate(nos_viol):
        cor = cmap(i % 20)
        ax.plot(df.index, df[c], color=cor, linewidth=1.6, label=c)
        horas = viola.index[viola[c]]
        ax.scatter(horas, df.loc[horas, c], color=cor, s=22, zorder=3)

    ax.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    ax.set_title('Tensão por nó: nós que violam em cor, demais em cinza', fontsize=9)
    ax.set_xlabel('Hora', fontsize=8)
    ax.set_ylabel('p.u.', fontsize=8)
    ax.set_xticks(range(0, cfg["simulation_time"] + 1, 3))
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.3)
    if nos_viol:
        ax.legend(fontsize=7, loc='center left', bbox_to_anchor=(1.01, 0.5))
    plt.tight_layout()
    plt.show()

    # resumo hora por hora
    for h in viola.index:
        nos = list(viola.columns[viola.loc[h]])
        if nos:
            print(f"Hora {h}: {', '.join(nos)}")


def boxplot_tensao_hora(res, cfg):
    # uma caixa por hora, com a tensão de todos os nós
    df = res["tensoes"]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.boxplot([df.loc[h].dropna() for h in df.index], positions=list(df.index), widths=0.6)
    ax.axhline(cfg["pumin"], color='r', linestyle='--', linewidth=0.8)
    ax.axhline(cfg["pumax"], color='r', linestyle='--', linewidth=0.8)
    ax.set_title(f'Tensão por hora: {cfg["nome"]}', fontsize=9)
    ax.set_xlabel('Hora', fontsize=8)
    ax.set_ylabel('p.u.', fontsize=8)
    ax.set_xticks(range(0, cfg["simulation_time"], 3))
    ax.tick_params(labelsize=8)
    plt.tight_layout()
    plt.show()


def boxplot_cenarios(resultados, qual="tensoes"):
    # uma caixa por cenário. qual = "tensoes", "linha_pu" ou "trafo_pu"
    nomes = list(resultados)
    dados = []
    for nome in nomes:
        d = resultados[nome][qual].values.flatten()
        dados.append(d[~np.isnan(d)])

    cfg = resultados[nomes[0]]["cfg"]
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
