def formatar(ax, titulo, ylabel, T):
    ax.set_title(titulo, fontsize=9)
    ax.set_xlabel('hora', fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    ax.set_xticks(range(0, T + 1, 3))
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.3)

def plotar(res, cfg, nome):
    T = cfg["simulation_time"]
    h = np.arange(T)
    linhas, trafos = carregamento(res)
    cores = ['tab:red', 'tab:blue', 'tab:green']
    fig, ax = plt.subplots(2, 3, figsize=(16, 8))
    fig.suptitle(nome, fontsize=11)

    # 1. potência na subestação (negativo = fluxo reverso)
    a = ax[0, 0]
    a.plot(h, res['P_sub'], color='tab:blue', label='P na subestação')
    a.axhline(0, color='k', linewidth=0.8)
    a.fill_between(h, res['P_sub'], 0, where=res['P_sub'] < 0, color='tab:red', alpha=0.3, label='fluxo reverso')
    a.legend(fontsize=7)
    formatar(a, 'Potência ativa na subestação', 'kW', T)

    # 2. tensão máxima e mínima por fase
    a = ax[0, 1]
    for f, cor in zip((1, 2, 3), cores):
        df = tensoes_df(res, f)
        a.fill_between(h, df.min(axis=1), df.max(axis=1), color=cor, alpha=0.25, label=f'fase {"ABC"[f-1]}')
        a.plot(h, df.max(axis=1), color=cor, linewidth=0.8)
        a.plot(h, df.min(axis=1), color=cor, linewidth=0.8)
    a.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
    a.axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    a.legend(fontsize=7, loc='lower left')
    formatar(a, 'Tensão máxima e mínima por fase', 'p.u.', T)

    # 3. carregamento de linhas e transformadores
    a = ax[0, 2]
    for i in range(linhas.shape[0]):
        a.plot(h, linhas[i], color='lightgray', linewidth=0.7)
    a.plot([], [], color='lightgray', label='linhas')
    for i, t in enumerate(res['names']['trafos']):
        a.plot(h, trafos[i], linewidth=1.3, label=f'trafo {t}')
    a.axhline(1.0, color='r', linestyle='--', linewidth=0.8)
    a.legend(fontsize=7, loc='upper left')
    formatar(a, 'Carregamento (corrente máx / nominal)', 'p.u.', T)

    # 4. balanço de potência
    a = ax[1, 0]
    a.plot(h, res['load_kW'].sum(axis=0), color='k', label='carga')
    if len(res['pv_kW']):
        a.plot(h, res['pv_kW'].sum(axis=0), color='tab:orange', label='PV')
    if len(res['sto_kW']):
        a.plot(h, res['sto_kW'].sum(axis=0), color='tab:green', label='storage (+ descarga)')
    a.plot(h, res['P_sub'], color='tab:blue', linestyle='--', label='subestação')
    a.axhline(0, color='k', linewidth=0.6)
    a.legend(fontsize=7)
    formatar(a, 'Balanço de potência', 'kW', T)

    # 5. perdas
    a = ax[1, 1]
    a.plot(h, res['perdas_kW'], color='tab:purple', label='ativas (kW)')
    a.plot(h, res['perdas_kvar'], color='tab:gray', label='reativas (kvar)')
    a.legend(fontsize=7)
    formatar(a, 'Perdas no sistema', 'kW / kvar', T)

    # 6. SOC dos storages (ou potência das cargas se não houver storage)
    a = ax[1, 2]
    if len(res['sto_soc']):
        for i, s in enumerate(res['names']['stos']):
            a.plot(h, 100 * res['sto_soc'][i], label=s)
        a.legend(fontsize=6, ncol=2)
        formatar(a, 'Estado de carga dos storages', '% SOC', T)
    else:
        for i in range(res['load_kW'].shape[0]):
            a.plot(h, res['load_kW'][i], linewidth=0.8)
        formatar(a, 'Potência ativa de cada carga', 'kW', T)
    plt.tight_layout()
    plt.show()

def plota_violacoes(res, cfg, nome):
    T = cfg["simulation_time"]
    df = tensoes_df(res)
    viol = (df < pumin) | (df > pumax)
    nos_viol = list(viol.columns[viol.any()])
    nos_ok = [c for c in df.columns if c not in nos_viol]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for c in nos_ok:
        ax.plot(df.index, df[c], color='lightgray', linewidth=0.7)
    cmap = plt.cm.tab20
    for i, c in enumerate(nos_viol[:20]):                 # no máximo 20 nós coloridos
        horas = viol.index[viol[c]]
        ax.plot(df.index, df[c], color=cmap(i % 20), linewidth=1.4, label=c)
        ax.scatter(horas, df.loc[horas, c], color=cmap(i % 20), s=20, zorder=3)
    ax.axhline(pumin, color='r', linestyle='--', linewidth=0.8)
    ax.axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    if nos_viol:
        ax.legend(fontsize=6, loc='center left', bbox_to_anchor=(1.01, 0.5))
    formatar(ax, f'{nome}: nós que violam em cor, demais em cinza', 'p.u.', T)
    plt.tight_layout()
    plt.show()

def plotar_ilha(res, cfg, nome):
    i = res['ilha']
    T = cfg["simulation_time"]
    h = np.arange(T)
    fig, ax = plt.subplots(1, 2, figsize=(12, 3.8))
    fig.suptitle(f'{nome}: operação ilhada da linha {cfg["linhailha"]}', fontsize=10)
    ax[0].plot(h, res['gfm_kW'], color='tab:green', label='potência que o storage entrega à ilha')
    ax[0].axhline(i['Pmax'], color='r', linestyle='--', linewidth=0.8, label='potência máx do storage')
    ax[0].axvline(i['h0'], color='k', linestyle=':', linewidth=0.8)
    formatar(ax[0], 'Demanda líquida da ilha', 'kW', T)
    ax[0].legend(fontsize=7)
    ax[1].plot(h, i['E'], color='tab:blue', label='energia armazenada')
    ax[1].axhline(i['Emin'], color='r', linestyle='--', linewidth=0.8, label='reserva')
    ax[1].axvline(i['h0'], color='k', linestyle=':', linewidth=0.8)
    if i['falha_h'] is not None:
        ax[1].axvline(i['falha_h'], color='r', linewidth=1.5, label=f'colapso às {i["falha_h"]} h')
    formatar(ax[1], 'Energia dos storages da ilha', 'kWh', T)
    ax[1].legend(fontsize=7)
    plt.tight_layout()
    plt.show()