# Funções para LER o estado atual do circuito.
# Nenhuma função deste arquivo executa Solve(), configura o OpenDSS
# ou altera o cenário.

import numpy as np


def _correntes_primeiro_terminal(elemento):
    """Retorna as magnitudes das correntes do primeiro terminal."""
    ncond = elemento.NumConductors
    correntes = np.asarray(elemento.CurrentsMagAng, dtype=float)
    return correntes[0:2 * ncond:2]


def coletar_resultados(
    DSSCircuit,
    Trafonames,
    Linenames,
    Loadnames,
    Pvnames=None,
    Storagenames=None
):
    """
    Lê os resultados de UM ponto de operação já resolvido.

    Em simulação diária, chame esta função depois de cada Solve() e
    guarde o retorno em uma lista. A função não avança o tempo.
    """
    Pvnames = Pvnames or []
    Storagenames = Storagenames or []

    amostra = {
        'P_sub': float(-DSSCircuit.TotalPower[0]),
        'Q_sub': float(-DSSCircuit.TotalPower[1]),
        'perdas_kW': float(DSSCircuit.Losses[0] / 1000),
        'perdas_kvar': float(DSSCircuit.Losses[1] / 1000),
        'tensoes_fases': {},
        'linha_amp': {},
        'linha_nominal': {},
        'trafo_amp': {},
        'trafo_nominal': {},
        'cargas_kW': {},
        'cargas_kvar': {},
        'pv_kW': {},
        'pv_kvar': {},
        'storage_kW': {},
        'storage_kvar': {},
    }

    # Nomes e tensões são coletados juntos para manter o alinhamento.
    for fase in (1, 2, 3):
        nomes = DSSCircuit.AllNodeNamesByPhase(fase)
        valores = DSSCircuit.AllNodeVmagPUByPhase(fase)
        amostra['tensoes_fases'][fase] = {
            nome: float(valor)
            for nome, valor in zip(nomes, valores)
            if not nome.lower().startswith('reg')
        }

    # Linhas: corrente máxima do primeiro terminal / corrente nominal.
    for nome in Linenames:
        DSSCircuit.SetActiveElement(f'Line.{nome}')
        elemento = DSSCircuit.ActiveElement
        correntes = _correntes_primeiro_terminal(elemento)
        amostra['linha_amp'][nome] = float(np.max(correntes)) if len(correntes) else np.nan
        amostra['linha_nominal'][nome] = float(elemento.NormalAmps)

    # Transformadores: mesma leitura do primeiro terminal, excluindo reguladores.
    for nome in Trafonames:
        if nome.lower().startswith('reg'):
            continue
        DSSCircuit.SetActiveElement(f'Transformer.{nome}')
        elemento = DSSCircuit.ActiveElement
        correntes = _correntes_primeiro_terminal(elemento)
        amostra['trafo_amp'][nome] = float(np.max(correntes)) if len(correntes) else np.nan
        amostra['trafo_nominal'][nome] = float(elemento.NormalAmps)

    for nome in Loadnames:
        DSSCircuit.SetActiveElement(f'Load.{nome}')
        potencias = DSSCircuit.ActiveElement.TotalPowers
        amostra['cargas_kW'][nome] = float(potencias[0])
        amostra['cargas_kvar'][nome] = float(potencias[1])

    for nome in Pvnames:
        DSSCircuit.SetActiveElement(f'PVSystem.{nome}')
        potencias = DSSCircuit.ActiveElement.TotalPowers
        amostra['pv_kW'][nome] = float(potencias[0])
        amostra['pv_kvar'][nome] = float(potencias[1])

    for nome in Storagenames:
        DSSCircuit.SetActiveElement(f'Storage.{nome}')
        potencias = DSSCircuit.ActiveElement.TotalPowers
        amostra['storage_kW'][nome] = float(potencias[0])
        amostra['storage_kvar'][nome] = float(potencias[1])

    return amostra
