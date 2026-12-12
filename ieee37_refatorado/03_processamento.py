# Converte as amostras coletadas em DataFrames e calcula o resumo.
# Não executa nem configura o OpenDSS.

import numpy as np
import pandas as pd


def _dataframe_por_chave(amostras, chave):
    """Monta DataFrame horário a partir de dicionários guardados por amostra."""
    return pd.DataFrame([amostra[chave] for amostra in amostras]).reset_index(drop=True)


def processar_resultados(amostras, pumin=0.93, pumax=1.05):
    if not amostras:
        raise ValueError("A lista de amostras está vazia.")

    # Tensões: uma coluna por nó, mantendo os nomes coletados em cada Solve().
    tensoes_por_fase = []
    for fase in (1, 2, 3):
        df_fase = pd.DataFrame([
            amostra['tensoes_fases'].get(fase, {}) for amostra in amostras
        ])
        tensoes_por_fase.append(df_fase)

    tensoes = pd.concat(tensoes_por_fase, axis=1)
    tensoes = tensoes.loc[:, ~tensoes.columns.duplicated()]
    tensoes = tensoes.replace(0, np.nan)

    # Correntes divididas pelas respectivas correntes nominais.
    linha_amp = _dataframe_por_chave(amostras, 'linha_amp')
    linha_nominal = _dataframe_por_chave(amostras, 'linha_nominal')
    linha_pu = linha_amp.divide(linha_nominal).replace([np.inf, -np.inf], np.nan)

    trafo_amp = _dataframe_por_chave(amostras, 'trafo_amp')
    trafo_nominal = _dataframe_por_chave(amostras, 'trafo_nominal')
    trafo_pu = trafo_amp.divide(trafo_nominal).replace([np.inf, -np.inf], np.nan)

    sistema = pd.DataFrame({
        'P_sub': [a['P_sub'] for a in amostras],
        'Q_sub': [a['Q_sub'] for a in amostras],
        'perdas_kW': [a['perdas_kW'] for a in amostras],
        'perdas_kvar': [a['perdas_kvar'] for a in amostras],
        'carga_kW': [sum(a['cargas_kW'].values()) for a in amostras],
        'carga_kvar': [sum(a['cargas_kvar'].values()) for a in amostras],
    })

    if any(a['pv_kW'] for a in amostras):
        sistema['pv_kW'] = [-sum(a['pv_kW'].values()) for a in amostras]
        sistema['pv_kvar'] = [-sum(a['pv_kvar'].values()) for a in amostras]

    if any(a['storage_kW'] for a in amostras):
        sistema['storage_kW'] = [-sum(a['storage_kW'].values()) for a in amostras]
        sistema['storage_kvar'] = [-sum(a['storage_kvar'].values()) for a in amostras]

    def maximo(df):
        return float(df.max().max()) if not df.empty else float('nan')

    def minimo(df):
        return float(df.min().min()) if not df.empty else float('nan')

    resumo = {
        'V máx (pu)': maximo(tensoes),
        'V mín (pu)': minimo(tensoes),
        'nós-hora sobretensão': int((tensoes > pumax).to_numpy().sum()),
        'nós-hora subtensão': int((tensoes < pumin).to_numpy().sum()),
        'linhas sobrecarregadas': int((linha_pu > 1).any().sum()),
        'carreg. máx linha (pu)': maximo(linha_pu),
        'trafos sobrecarregados': int((trafo_pu > 1).any().sum()),
        'carreg. máx trafo (pu)': maximo(trafo_pu),
        'fluxo reverso máx (kW)': float(max(0.0, -sistema['P_sub'].min())),
        'horas com fluxo reverso': int((sistema['P_sub'] < 0).sum()),
        'perdas (kWh)': float(sistema['perdas_kW'].sum()),
    }

    carga_total = sistema['carga_kW'].sum()
    resumo['perdas (% da carga)'] = (
        100 * sistema['perdas_kW'].sum() / carga_total
        if carga_total else float('nan')
    )

    return {
        'tensoes': tensoes,
        'linha_pu': linha_pu,
        'trafo_pu': trafo_pu,
        'sistema': sistema,
        'resumo': resumo,
    }
