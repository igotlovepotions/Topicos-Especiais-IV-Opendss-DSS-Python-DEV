# EXEMPLO DE USO NO NOTEBOOK
# Este arquivo é um modelo. Os comandos de cada cenário ficam aqui,
# escritos manualmente. Nenhuma função executa ou configura simulações.

# ---------- CENÁRIO 1: BASE ----------

mydir = r'C:\caminho\para\seu\IEEE37'
DSSText.Command = 'Compile ' + mydir + r'\ieee37.dss'

Elenames = DSSCircuit.AllElementNames
Loadnames = DSSCircuit.Loads.AllNames
Busnames = DSSCircuit.AllBusNames
Trafonames = DSSCircuit.Transformers.AllNames
Linenames = DSSCircuit.Lines.AllNames
Pvnames = []
Storagenames = []

DSSText.Command = 'set normvminpu=0.93'
DSSText.Command = 'set normvmaxpu=1.05'
DSSText.Command = 'set loadmult=1.0'
DSSText.Command = 'set controlmode=static'
DSSText.Command = 'set mode=daily'
DSSText.Command = 'set stepsize=1h'
DSSText.Command = 'set number=1'
DSSText.Command = 'set maxcontroliter=100'

# O loop e o Solve() permanecem explícitos no cenário.
amostras_base = []
for hora in range(24):
    DSSSolution.Solve()
    amostras_base.append(
        coletar_resultados(
            DSSCircuit, Trafonames, Linenames, Loadnames,
            Pvnames=Pvnames, Storagenames=Storagenames
        )
    )

resultado_base = processar_resultados(amostras_base)

# Plots individuais do cenário base.
plotar_tensao_fases(resultado_base['tensoes'], titulo='Cenário base')
plotar_tensao_barras(resultado_base['tensoes'])
plotar_carregamento(
    resultado_base['linha_pu'], resultado_base['trafo_pu'],
    titulo='Carregamento - cenário base'
)
plotar_subestacao(resultado_base['sistema'], titulo='Subestação - cenário base')
plotar_boxplot_tensao(resultado_base['tensoes'])
plotar_nos_violam(resultado_base['tensoes'])


# ---------- CENÁRIO 2: COM PV ----------
# Compile novamente e escreva aqui os comandos específicos de PV.
# Atualize as listas de nomes após criar os elementos.

# DSSText.Command = 'Compile ' + mydir + r'\ieee37.dss'
# ... comandos manuais para criar/configurar PV ...
# Pvnames = DSSCircuit.PVSystems.AllNames

# amostras_pv = []
# for hora in range(24):
#     DSSSolution.Solve()
#     amostras_pv.append(
#         coletar_resultados(
#             DSSCircuit, Trafonames, Linenames, Loadnames,
#             Pvnames=Pvnames, Storagenames=Storagenames
#         )
#     )
#
# resultado_pv = processar_resultados(amostras_pv)


# ---------- COMPARAÇÃO ----------
# Execute depois de processar os cenários que deseja comparar.
#
# tabela = comparar_cenarios({
#     'Base': resultado_base,
#     'PV': resultado_pv
# })
