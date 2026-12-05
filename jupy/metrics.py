def resumo(res, cfg):
    df = tensoes_df(res)
    linhas, trafos = carregamento(res)
    P = res['P_sub']
    carga = res['load_kW'].sum()
    out = {
        'V máx (pu)'                : df.max().max(),
        'V mín (pu)'                : df.min().min(),
        'nós-hora com sobretensão'  : int((df > pumax).values.sum()),
        'nós-hora com subtensão'    : int((df < pumin).values.sum()),
        'linhas sobrecarregadas'    : int((linhas > 1).any(axis=1).sum()),
        'carreg. máx linha (pu)'    : linhas.max(),
        'trafos sobrecarregados'    : int((trafos > 1).any(axis=1).sum()),
        'carreg. máx trafo (pu)'    : trafos.max(),
        'fluxo reverso máx (kW)'    : max(0.0, -P.min()),
        'horas com fluxo reverso'   : int((P < 0).sum()),
        'energia das cargas (kWh)'  : carga,
        'energia do PV (kWh)'       : res['pv_kW'].sum(),
        'storage descarregado (kWh)': np.clip(res['sto_kW'], 0, None).sum(),
        'perdas (kWh)'              : res['perdas_kW'].sum(),
        'perdas (% da carga)'       : 100 * res['perdas_kW'].sum() / carga if carga else np.nan,
        'sobrevivência da ilha (h)' : res['ilha']['sobrevive_h'] if 'ilha' in res else np.nan,
    }
    return out

def faixa(horas):
    # [0,1,2,5,6] vira "0 a 2, 5 a 6"
    partes, ini, ant = [], None, None
    for h in horas:
        if ini is None: ini = ant = h
        elif h == ant + 1: ant = h
        else: partes.append((ini, ant)); ini = ant = h
    if ini is not None: partes.append((ini, ant))
    return ', '.join(str(a) if a == b else f'{a} a {b}' for a, b in partes)

def imprimir_resultados(res, cfg, nome):
    r = res['resumo']
    print('=' * 70)
    print(f'RESULTADOS: {nome}')
    print('=' * 70)
    print(f"Energia entregue pela subestação : {res['P_sub'].sum():10.1f} kWh")
    print(f"Energia das cargas               : {r['energia das cargas (kWh)']:10.1f} kWh")
    print(f"Energia gerada pelo PV           : {r['energia do PV (kWh)']:10.1f} kWh")
    print(f"Perdas ativas                    : {r['perdas (kWh)']:10.1f} kWh  ({r['perdas (% da carga)']:.2f}% da carga)")
    print(f"Perdas reativas                  : {res['perdas_kvar'].sum():10.1f} kvarh")
    print(f"Fluxo reverso máximo             : {r['fluxo reverso máx (kW)']:10.1f} kW  em {r['horas com fluxo reverso']} hora(s)")
    print(f"Tensão máx / mín                 : {r['V máx (pu)']:.3f} / {r['V mín (pu)']:.3f} pu (limites {pumin} a {pumax})")

    df = tensoes_df(res)
    viol = (df < pumin) | (df > pumax)
    nos = list(viol.columns[viol.any()])
    print(f"\nNós com violação de tensão: {len(nos)}")
    for n in nos[:8]:
        horas = list(viol.index[viol[n]])
        print(f"   nó {n}: {df.loc[horas, n].min():.3f} a {df.loc[horas, n].max():.3f} pu, horas {faixa(horas)}")
    if len(nos) > 8:
        print(f"   ... e mais {len(nos) - 8} nós (veja o gráfico de violações)")

    linhas, trafos = carregamento(res)
    for tipo, mat, nomes in (('linha', linhas, res['names']['lines']), ('trafo', trafos, res['names']['trafos'])):
        sobre = [(nomes[i], mat[i].max(), faixa(list(np.where(mat[i] > 1)[0]))) for i in range(len(nomes)) if (mat[i] > 1).any()]
        print(f"\nSobrecarga em {tipo}s: {len(sobre)}")
        for n, m, hs in sobre:
            print(f"   {tipo} {n}: máximo {m:.2f} pu, horas {hs}")

    if 'ilha' in res:
        i = res['ilha']
        print(f"\nILHAMENTO da linha {cfg['linhailha']} às {i['h0']} h")
        print(f"   barras da ilha: {', '.join(i['barras'])}")
        print(f"   storages na ilha: {', '.join(i['sto']) or 'nenhum'} | PVs na ilha: {', '.join(i['pv']) or 'nenhum'}")
        print(f"   cargas cortadas ({len(i['cortadas'])}): {', '.join(i['cortadas']) or 'nenhuma'}")
        print(f"   energia disponível: {i['E0']:.0f} kWh (reserva {i['Emin']:.0f} kWh) | potência máxima do storage: {i['Pmax']:.0f} kW")
        if i['sobreviveu_tudo']:
            print(f"   RESULTADO: a ilha sobreviveu até o fim da simulação ({i['sobrevive_h']} h)")
        else:
            print(f"   RESULTADO: a ilha colapsa às {i['falha_h']} h, sobreviveu {i['sobrevive_h']} h")
    print()