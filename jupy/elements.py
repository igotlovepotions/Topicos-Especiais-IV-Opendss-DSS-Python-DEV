def lista(nomes):
    # o OpenDSS devolve ['NONE'] quando não existe nenhum elemento do tipo
    return [n for n in nomes if n.lower() != 'none']

def get_element_names(verbose=False):
    ctx = {
        'loads'    : lista(DSSCircuit.Loads.AllNames),
        'buses'    : lista(DSSCircuit.AllBusNames),
        'trafos'   : lista(DSSCircuit.Transformers.AllNames),
        'lines'    : lista(DSSCircuit.Lines.AllNames),
        'pvs'      : lista(DSSCircuit.PVSystems.AllNames),
        'storages' : lista(DSSCircuit.Storages.AllNames),
    }
    ctx['onlytrafo'] = [n for n in ctx['trafos'] if 'reg' not in n.lower()]
    if verbose:
        print('Barras:', len(ctx['buses']), '| Cargas:', len(ctx['loads']), '| Linhas:', len(ctx['lines']),
              '| Trafos:', ctx['onlytrafo'], '| PVs:', len(ctx['pvs']), '| Storages:', len(ctx['storages']))
    return ctx

def pvsystem(nome, phases, bus1, pmpp, kva, kv, conn):
    for n, b in zip(nome, bus1):
        cmd = (f"New PVSystem.{n} phases={phases} bus1={b} kv={kv} conn={conn} "
               f"irrad=1.0 pmpp={pmpp} kva={kva} temperature=25 pf=1 "
               f"%cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT "
               f"Daily=Irrad Tdaily=Temp")
        DSSText.Command = cmd

def storage(nome, phases, bus1, kv, conn, kWrated, kWhrated, stored, reserve):
    for n, b in zip(nome, bus1):
        DSSText.Command = (f"New Storage.{n} phases={phases} bus1={b} kv={kv} conn={conn} "
                           f"kWrated={kWrated} kWhrated={kWhrated} %stored={stored} %reserve={reserve} "
                           f"effcurve=Effic dispmode=follow daily=dispatch_shape pf=1")

def bus_de(elemento):
    DSSCircuit.SetActiveElement(elemento)
    return DSSCircuit.ActiveElement.BusNames[0].split('.')[0].lower()

def barras_da_ilha(linha, ctx):
    # monta o grafo de barras (linhas e trafos), tira a linha aberta e faz uma busca a partir da fonte.
    # as barras que a busca não alcança formam a ilha
    graf = {}
    for tipo, nomes in (('Line', ctx['lines']), ('Transformer', ctx['trafos'])):
        for n in nomes:
            if tipo == 'Line' and n.lower() == linha.lower():
                continue
            DSSCircuit.SetActiveElement(f'{tipo}.{n}')
            b = [x.split('.')[0].lower() for x in DSSCircuit.ActiveElement.BusNames]
            graf.setdefault(b[0], set()).add(b[1])
            graf.setdefault(b[1], set()).add(b[0])
    DSSCircuit.SetActiveElement(FONTE)
    inicio = DSSCircuit.ActiveElement.BusNames[0].split('.')[0].lower()
    visitadas, fila = {inicio}, [inicio]
    while fila:
        for viz in graf.get(fila.pop(), []):
            if viz not in visitadas:
                visitadas.add(viz)
                fila.append(viz)
    return {b.lower() for b in ctx['buses']} - visitadas

def prop(elemento, nome):
    DSSCircuit.SetActiveElement(elemento)
    return float(DSSCircuit.ActiveElement.Properties(nome).Val)

def ilhamento(cfg, ctx):
    linha = cfg["linhailha"]
    barras = barras_da_ilha(linha, ctx)
    sto_ilha = [s for s in ctx['storages'] if bus_de('Storage.' + s) in barras]
    pv_ilha  = [p for p in ctx['pvs']      if bus_de('PVSystem.' + p) in barras]

    # estado dos storages da ilha antes de abrir a linha (energia que eles têm para segurar a ilha)
    E0 = Emin = Emax = Pmax = 0.0
    for s in sto_ilha:
        kwh = prop('Storage.' + s, 'kWhrated')
        DSSCircuit.SetActiveElement('Storage.' + s)
        soc = DSSCircuit.Storages.puSOC
        E0   += soc * kwh
        Emin += prop('Storage.' + s, '%reserve') / 100 * kwh
        Emax += kwh
        Pmax += prop('Storage.' + s, 'kWrated')

    # barra da ilha que fica na ponta da linha aberta: ali entra a fonte que representa o storage formador de rede
    DSSCircuit.SetActiveElement('Line.' + linha)
    pontas = [x.split('.')[0].lower() for x in DSSCircuit.ActiveElement.BusNames]
    bus_ref = [b for b in pontas if b in barras][0]

    DSSText.Command = f"Open Line.{linha} Term=1"
    cortadas = []
    for nome, kw in cfg["cargas_ilha"][:cfg["n_corte"]]:
        DSSText.Command = f"Edit Load.{nome} enabled=no"
        cortadas.append(nome)
    for s in sto_ilha:
        DSSText.Command = f"Edit Storage.{s} enabled=no"
    DSSText.Command = (f"New Vsource.gfm bus1={bus_ref} phases=3 basekv={cfg['kv_ilha']} pu=1.0 "
                       f"MVAsc3=100 MVAsc1=100")
    return dict(barras=sorted(barras), bus_ref=bus_ref, sto=sto_ilha, pv=pv_ilha, cortadas=cortadas,
                E0=E0, Emin=Emin, Emax=Emax, Pmax=Pmax, h0=cfg["hora_ilha"])

def sobrevivencia(res, info, cfg):
    T = cfg["simulation_time"]
    E = info['E0']
    Ehist = np.full(T, np.nan)
    falha = None
    for h in range(info['h0'], T):
        P = res['gfm_kW'][h]                    # kW que o storage precisa entregar nessa hora (1 h)
        if falha is None and (P > info['Pmax'] or E - P < info['Emin']):
            falha = h
        E = min(info['Emax'], max(info['Emin'], E - P))
        Ehist[h] = E
    info['E'] = Ehist
    info['falha_h'] = falha
    info['sobrevive_h'] = (falha if falha is not None else T) - info['h0']
    info['sobreviveu_tudo'] = falha is None
    return info