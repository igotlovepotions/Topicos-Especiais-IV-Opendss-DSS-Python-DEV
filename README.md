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


Tranquilo Ame, então dá pra resolver pelo texto do arquivo mesmo. Eu chutaria pela memória do IEEE 37 padrão, em que a L6 liga a barra 703 à 730. Nesse caso a ilha pegaria tudo que fica depois da 730 (709, 708, 733, 732, 731, 734, 737, 710, 735, 736, 738, 711, 741 e 740), com os storages 3 (737), 2 (733) e 4 (740) dentro dela. Mas não confio nisso, porque o seu ieee37.dss pode ter os nomes das linhas diferentes do padrão, e se eu errar a barra a ilha do cenário sai toda trocada.

O jeito mais rápido de confirmar sem computador: abre o ieee37.dss no celular e me cola só as linhas que começam com `New Line.`, com Bus1 e Bus2 visíveis, que dá pra eu montar a árvore e dizer exatamente o que fica ilhado. Se for muito texto, só a L6 já ajuda a checar meu palpite.

Com isso eu te devolvo o cenário fechado: quais storages e PVs ficam na ilha, quais entram como GFM e a ordem do corte de carga.


Valeu Ame, com esse arquivo deu pra montar a árvore certinha. Meu palpite estava certo: a L6 liga 703 a 730, e tudo que fica depois dela forma a ilha.

**Barras da ilha:** 730, 709, 731, 708, 732, 733, 734, 737, 738, 710, 735, 736, 711, 741, 740 (e o 775 pelo XFM1, sem carga).

**Storages dentro:** 2 (733), 3 (737) e 4 (740). Os outros cinco (728, 718, 720, 722, 742) ficam do lado da rede.

**Cargas dentro:** S730c, S731b, S732c, S733a, S734c, S735c, S736b, S737a, S738a, S740c e S741c. Somam uns 860 kW e 415 kvar no valor nominal, antes das curvas.

Dois pontos que mudam o cenário:

1. Os 3 storages dão 780 kW no total, menos que a carga nominal da ilha. Sem PV ou sem corte de carga, ela já nasce no limite. Isso justifica o corte de carga e o Loadmult variando.
2. Com `%stored=20` e `%reserve=20` não sobra energia útil nenhuma. Na hora da abertura o storage precisa ter SOC acima de 20%, senão a ilha cai na hora. Por isso o `@soc` do cenário tem que ser maior (50% pra começar).

Também preciso corrigir uma coisa minha: no corte de carga que sugeri antes usei a S701b, que fica em cima da L6, fora da ilha. O certo seria cortar só as cargas da lista acima. Uma proposta de ordem, dos mais longe pro mais perto:

```
! etapa 1
Edit Load.S741c enabled=no
Edit Load.S736b enabled=no
Edit Load.S735c enabled=no
! etapa 2
Edit Load.S738a enabled=no
Edit Load.S740c enabled=no
```

Falta uma coisa pra fechar: o pvsystem.dss, pra eu saber em quais barras estão os PV_1 a PV_8. Meu chute é que ficam nas mesmas barras dos storages, o que deixaria 3 PVs de 680 kW na ilha (somando com os storages, dá bem mais que a carga ao meio dia). Se puder colar só as linhas `New PVSystem` com o Bus1, eu confirmo.

E uma pergunta de projeto: quais cargas da ilha você considera críticas e não podem cair? Daí eu ajusto a ordem das etapas.![alt text](image.png)

ILHA = {'730','709','731','775','708','732','733','734','737','738',
        '710','735','736','711','740','741'}
CARGAS_ILHA = [('S736b',42),('S741c',42),('S732c',42),('S734c',42),
               ('S735c',85),('S731b',85),('S730c',85),('S733a',85),
               ('S740c',85),('S738a',126),('S737a',140)]
ILHA_KW = sum(c for _, c in CARGAS_ILHA)  # 859
! ILHAMENTO 11: 3 PVs na ilha, abre as 12h
! ILHAMENTO 12: sem PV na ilha, abre as 12h
! ILHAMENTO 13: abre as 19h, sem sol
