def varredura_pv(fatores, nome='Varredura PV (1ª violação)', **alt):
    # sobe o PV de todas as barras ao mesmo tempo e para na primeira rodada com violação.
    # só essa última rodada é mostrada e guardada em RES
    base = montar_cfg(pv=True, storage=False, ilhamento=False, loadmult=1, **alt)
    setup_circuit()
    pico = demanda_pico() * base["loadmult"]
    n_pv = len(base["pv_params"]["nome"])
    violou = False
    for f in fatores:
        cfg = copy.deepcopy(base)
        cfg["pv_params"]["pmpp"] = base["pv_params"]["pmpp"] * f
        cfg["pv_params"]["kva"]  = base["pv_params"]["kva"] * f
        res = simular(cfg, plots=False, verbose=False)
        r = res['resumo']
        violou = (r['nós-hora com sobretensão'] > 0 or r['linhas sobrecarregadas'] > 0
                  or r['trafos sobrecarregados'] > 0)
        if violou:
            break
    instalado = cfg["pv_params"]["pmpp"] * n_pv
    if violou:
        print(f"Primeira violação com pmpp = {cfg['pv_params']['pmpp']:.0f} kW por PV "
              f"({instalado:.0f} kW instalados, {100*instalado/pico:.0f}% da demanda de pico)")
    else:
        print('Nenhuma violação de sobretensão ou sobrecarga nos valores testados, aumente a lista de fatores')
    RES[nome] = res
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
    imprimir_resultados(res, cfg, nome)
    plotar(res, cfg, nome)
    plota_violacoes(res, cfg, nome)
    return tab

def comparar(nomes, titulo=''):
    nomes = [n for n in nomes if n in RES]
    tab = pd.DataFrame({n: RES[n]['resumo'] for n in nomes})
    display(tab.round(2))
    fig, ax = plt.subplots(2, 2, figsize=(14, 8))
    fig.suptitle(titulo, fontsize=11)
    for n in nomes:
        res = RES[n]
        h = np.arange(len(res['P_sub']))
        linhas, _ = carregamento(res)
        ax[0, 0].plot(h, res['P_sub'], label=n)
        ax[0, 1].plot(h, tensoes_df(res).max(axis=1), label=n)
        ax[1, 0].plot(h, linhas.max(axis=0), label=n)
        ax[1, 1].plot(h, res['perdas_kW'], label=n)
    ax[0, 0].axhline(0, color='k', linewidth=0.6)
    ax[0, 1].axhline(pumax, color='r', linestyle='--', linewidth=0.8)
    ax[1, 0].axhline(1, color='r', linestyle='--', linewidth=0.8)
    T = len(h)
    formatar(ax[0, 0], 'Potência na subestação (negativo = fluxo reverso)', 'kW', T)
    formatar(ax[0, 1], 'Maior tensão do sistema', 'p.u.', T)
    formatar(ax[1, 0], 'Linha mais carregada', 'p.u.', T)
    formatar(ax[1, 1], 'Perdas ativas', 'kW', T)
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


    SERIES = ['P_sub', 'Q_sub', 'perdas_kW', 'perdas_kvar', 'gfm_kW']
MATRIZES = {'load_kW': 'loads', 'load_kvar': 'loads', 'pv_kW': 'pvs', 'sto_kW': 'stos',
            'sto_soc': 'stos', 'trafo_amp': 'trafos', 'line_amp': 'lines'}

def _json(x):
    # numpy e NaN viram tipos que o JSON aceita
    if isinstance(x, dict):                return {k: _json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):       return [_json(v) for v in x]
    if isinstance(x, np.ndarray):          return _json(x.tolist())
    if isinstance(x, np.integer):          return int(x)
    if isinstance(x, np.bool_):            return bool(x)
    if isinstance(x, (np.floating, float)): return None if np.isnan(x) else float(x)
    return x

def salvar_csv(pasta=None):
    # uma subpasta por cenário (na ordem em que foram rodados) e o config junto
    pasta = Path(pasta or pasta_resultados)
    pasta.mkdir(exist_ok=True)
    for velha in pasta.glob('[0-9][0-9]'):
        shutil.rmtree(velha)
    with open(pasta / 'config.json', 'w', encoding='utf-8') as fh:
        json.dump(_json(config), fh, indent=2, ensure_ascii=False)
    for ordem, (nome, res) in enumerate(RES.items()):
        d = pasta / f'{ordem:02d}'
        d.mkdir()
        pd.DataFrame({k: res[k] for k in SERIES}).to_csv(d / 'series.csv', index_label='hora')
        for k, elem in MATRIZES.items():
            pd.DataFrame(res[k], index=res['names'][elem]).to_csv(d / f'{k}.csv', index_label='elemento')
        for k, elem in (('line_rate', 'lines'), ('trafo_rate', 'trafos')):
            pd.Series(res[k], index=res['names'][elem], name='nominal').to_csv(d / f'{k}.csv', index_label='elemento')
        for f in (1, 2, 3):
            pd.DataFrame(res['V'][f], columns=res['nodes'][f]).to_csv(d / f'V_fase{f}.csv', index_label='hora')
        pd.Series(res['resumo']).to_csv(d / 'resumo.csv', header=['valor'], index_label='metrica')
        meta = {'nome': nome, 'ordem': ordem, 'names': res['names'], 'ilha': res.get('ilha')}
        with open(d / 'meta.json', 'w', encoding='utf-8') as fh:
            json.dump(_json(meta), fh, indent=2, ensure_ascii=False)
    print(f'{len(RES)} cenários salvos em {pasta.resolve()}')

def carregar_csv(pasta=None):
    pasta = Path(pasta or pasta_resultados)
    achados = []
    for d in pasta.iterdir():
        if (d / 'meta.json').exists():
            with open(d / 'meta.json', encoding='utf-8') as fh:
                achados.append((json.load(fh), d))
    RES.clear()
    for meta, d in sorted(achados, key=lambda x: x[0]['ordem']):
        s = pd.read_csv(d / 'series.csv', index_col=0)
        res = {k: s[k].values for k in SERIES}
        for k in MATRIZES:
            res[k] = pd.read_csv(d / f'{k}.csv', index_col=0).values.astype(float)
        for k in ('line_rate', 'trafo_rate'):
            res[k] = pd.read_csv(d / f'{k}.csv', index_col=0)['nominal'].values
        res['V'], res['nodes'] = {}, {}
        for f in (1, 2, 3):
            v = pd.read_csv(d / f'V_fase{f}.csv', index_col=0)
            res['V'][f], res['nodes'][f] = v.values, list(v.columns)
        res['names'] = meta['names']
        res['resumo'] = pd.read_csv(d / 'resumo.csv', index_col=0)['valor'].to_dict()
        if meta.get('ilha'):
            i = meta['ilha']
            i['E'] = np.array([np.nan if x is None else x for x in i['E']])
            res['ilha'] = i
        RES[meta['nome']] = res
    print(f'{len(RES)} cenários carregados de {pasta.resolve()}')
