def corrente_maxima(elem):
    ncond = elem.NumConductors
    return max(elem.CurrentsMagAng[0:2*ncond:2])

def potencia(tipo, nome):
    DSSCircuit.SetActiveElement(f'{tipo}.{nome}')
    e = DSSCircuit.ActiveElement
    if not e.Enabled:                      # elemento desligado (carga cortada, storage trocado pela fonte)
        return 0.0, 0.0
    p = e.TotalPowers
    return p[0], p[1]

def valores_nominais(tipo, nomes):
    out = []
    for n in nomes:
        DSSCircuit.SetActiveElement(f'{tipo}.{n}')
        out.append(DSSCircuit.ActiveElement.NormalAmps)
    return np.array(out, dtype=float)

def powerflow(cfg, ctx):
    T = cfg["simulation_time"]
    DSSText.Command = f'set normvminpu={pumin}'
    DSSText.Command = f'set normvmaxpu={pumax}'
    DSSText.Command = f'set loadmult = {cfg["loadmult"]}'

    DSSText.Command = 'reset'
    DSSText.Command = 'set controlmode=static'
    DSSText.Command = 'set mode=daily'
    DSSText.Command = 'set stepsize=1h'
    DSSText.Command = 'set number=1'

    loads, lines, trafos = ctx['loads'], ctx['lines'], ctx['onlytrafo']
    pvs, stos = ctx['pvs'], ctx['storages']

    res = {k: np.zeros(T) for k in ['P_sub', 'Q_sub', 'perdas_kW', 'perdas_kvar', 'gfm_kW']}
    res['load_kW']   = np.zeros((len(loads), T))
    res['load_kvar'] = np.zeros((len(loads), T))
    res['pv_kW']     = np.zeros((len(pvs), T))
    res['sto_kW']    = np.zeros((len(stos), T))
    res['sto_soc']   = np.zeros((len(stos), T))
    res['trafo_amp'] = np.zeros((len(trafos), T))
    res['line_amp']  = np.zeros((len(lines), T))
    res['trafo_rate'] = valores_nominais('Transformer', trafos)
    res['line_rate']  = valores_nominais('Line', lines)
    res['names'] = dict(loads=loads, lines=lines, trafos=trafos, pvs=pvs, stos=stos)
    busV = {1: [], 2: [], 3: []}
    info = None

    for h in range(T):
        if cfg["ilhamento"] and h == cfg["hora_ilha"]:
            info = ilhamento(cfg, ctx)
        DSSSolution.Solve()

        # potência na subestação: só a fonte principal (a fonte da ilha não entra aqui)
        p, q = potencia('Vsource', 'source')
        res['P_sub'][h], res['Q_sub'][h] = -p, -q
        res['perdas_kW'][h]   = DSSCircuit.Losses[0] / 1000
        res['perdas_kvar'][h] = DSSCircuit.Losses[1] / 1000
        if info is not None:
            res['gfm_kW'][h] = -potencia('Vsource', 'gfm')[0]

        for f in (1, 2, 3):
            busV[f].append(DSSCircuit.AllNodeVmagPUByPhase(f))

        for i, t in enumerate(trafos):
            DSSCircuit.SetActiveElement('Transformer.%s' % t)
            res['trafo_amp'][i, h] = corrente_maxima(DSSCircuit.ActiveElement)
        for i, l in enumerate(lines):
            DSSCircuit.SetActiveElement('Line.%s' % l)
            res['line_amp'][i, h] = corrente_maxima(DSSCircuit.ActiveElement)
        for i, l in enumerate(loads):
            res['load_kW'][i, h], res['load_kvar'][i, h] = potencia('Load', l)
        for i, p_ in enumerate(pvs):
            res['pv_kW'][i, h] = -potencia('PVSystem', p_)[0]        # positivo = gerando
        for i, s in enumerate(stos):
            res['sto_kW'][i, h] = -potencia('Storage', s)[0]         # positivo = descarregando
            DSSCircuit.SetActiveElement('Storage.%s' % s)
            res['sto_soc'][i, h] = DSSCircuit.Storages.puSOC

    res['V'] = {f: np.vstack(busV[f]) for f in (1, 2, 3)}
    res['nodes'] = {f: list(DSSCircuit.AllNodeNamesByPhase(f)) for f in (1, 2, 3)}
    if info is not None:
        res['ilha'] = sobrevivencia(res, info, cfg)
    return res

def tensoes_df(res, fase=None):
    fases = (1, 2, 3) if fase is None else (fase,)
    df = pd.concat([pd.DataFrame(res['V'][f], columns=res['nodes'][f]) for f in fases], axis=1)
    df = df.loc[:, ~df.columns.str.lower().str.startswith(IGNORAR_NOS)]
    return df.replace(0, np.nan)          # nó desenergizado vira NaN, não conta como violação

def carregamento(res):
    with np.errstate(divide='ignore', invalid='ignore'):
        linhas = np.where(res['line_rate'][:, None] > 0, res['line_amp'] / res['line_rate'][:, None], 0)
        trafos = np.where(res['trafo_rate'][:, None] > 0, res['trafo_amp'] / res['trafo_rate'][:, None], 0)
    return linhas, trafos