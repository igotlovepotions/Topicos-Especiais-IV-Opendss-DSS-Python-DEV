# Trabalho 934 - IEEE 37 barras / OpenDSS
Instalar tudo em: D:\projetos\opendss\trab\934
Saidas vao para:  D:\projetos\opendss\trab\934\resultados\<cenario>\

## Ordem de execucao (OpenDSS, um arquivo por vez)
1. c1_nopv_pico.dss       - Parte I, cenario 1 (sem PV, pico, daily)
2. c2_nopv_20.dss         - Parte I, cenario 2 (sem PV, 20% pico, daily)
3. c3_pv_20.dss           - Parte I, cenario 3 (PV, 20% pico, daily)
4. c4_pv_pico.dss         - Parte I, cenario 4 (PV, pico, daily)
5. c4b_hosting_capacity.dss - Parte I, aumento gradativo do PV
   (rodar logo apos o c4: usa Set GeneratorsMult = 1.1 a 2.0)
6. bess_central.dss       - Parte II, BESS central na barra 737 (300 kW/1200 kWh)
7. bess_distribuido.dss   - Parte II, 4 BESS de 75 kW/300 kWh nas barras 728/733/737/740
8. ilhamento.dss          - Parte III, microrrede ilhada (L17 aberto, GFM, BESS 100%)
9. python carga_corte.py  - Parte III, corte de carga por prioridade (4 cenarios)

## O que foi corrigido em relacao ao arquivo original
- Todos os caminhos padronizados em D:\projetos\opendss\trab\934
  (sem barra / no meio do caminho, sem mistura C:\... e D:\...)
- Cenarios 1-4 todos em mode=daily com loadshape real:
  BatchEdit Load.* daily=LoadProfile (o problema das 24 linhas identicas)
- PV dimensionado pela demanda total: 2457 kW de carga de pico ->
  8 PVSystem de pmpp=307,125 kW (8 barras com carga = >=20% das barras)
- BESS central corrigido: bus1=737.1.2.3 kv=4.8 (barra real, nao BESS_BUS),
  %stored=100 com %reserve=20 (antes estava %stored=20 -> bateria vazia)
- Ilhamento: EnergyMeter.ILHA dentro da ilha (L15), InvControl GFM no PV_3,
  BESS na ilha (barra 737), L17 aberto
- Corte de carga: logica de prioridade em carga_corte.py
  (dss Python - pip install dss)

## Microrrede (Parte III)
Ilha = lado 708 do L17: 708, 732, 733, 734, 737, 738, 710, 735, 736, 711, 740, 741
Carga da ilha: 689 kW | PV na ilha: PV_2(733), PV_3(737), PV_4(740) = 921 kW
BESS: 300 kW / 1200 kWh na barra 737, GFM no PV_3
