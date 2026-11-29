# Hosting Capacity IEEE 37 Bus

## Configuração geral

- **Modo:** `set mode=daily number=24 stepsize=1h`
- Plotar tensões em pu.
- **Limites de tensão (PRODIST):** 0,93 a 1,05 pu.
- **Sobrecarga:** corrente acima da `normamps` de linhas e kVA acima do nominal dos transformadores.
- A simulação terá, no mínimo, 24 horas. Não utilizar `snapshot`.

## Cenários da Parte I

| Simulação | Configuração |
|---|---|
| 1 | PV false, loadmult=1 |
| 2 | PV false, loadmult=0.2 |
| 3 | PV true, loadmult=1 |
| 4 | PV true, loadmult=0.2 |
| 5 | PV true, loadmult=1, pmpp=x |

## Cenários da Parte II

| Simulação | Configuração |
|---|---|
| 6 | PV true, loadmult=1, pmpp=x, Storage central |
| 7 | PV true, loadmult=1, pmpp=x, Storage distribuído |

## Cenário da Parte III

| Simulação | Configuração |
|---|---|
| 8 | Microgrid, load shedding, diferentes cenários, (ta longe depois decidir entre storage central ou distribuido) |

## Métricas por cenário

- Sobretensão e subtensão por barra (nome da barra + pu).
- Sobrecarga em linhas e transformadores.
- Fluxo reverso (potência negativa na subestação / início do alimentador).
- Perdas totais (kW e %).
- Perdas tranformadores e da linha e storage e os outros separados. em modulo e porcentuais 

## Lógica de tensão

1. Considerar 24 horas e, para cada barra, obter todas fases.
2. Obter os valores mínimo e máximo entre as fases por barra.
3. Retornar o nome da barra e o valor em pu.
4. Plotar os valores máximos e mínimos das 24 horas.

## Dimensionamento do PV

- **Soma das cargas de pico:** 2457 kW.
- **Potência instalada:** 8 PVSystems × 308 kW = 2457 kW.
- **kVA do inversor:** 308 por unidade.
- **Barras:** 728, 733, 737, 740, 718, 720, 722, 742.
(caso da siomulacao 5 air aumentasndo o pmpp ate o sistema nao aguentar)
---

## Parte II: Armazenamento

- **BESS central:** 1 unidade grande, perto da subestação ou do maior PV.
- **BESS distribuído:** várias unidades menores nas barras com PV.
- Mesma energia total nas duas abordagens, para comparação justa.
- Comparar tensão, perdas, fluxo reverso e sobrecarga.

## Dimensionamento do armazenamento
armazenmento distriubido 
- A potência em kW será igual à soma das potências dos PVs.
- **Potência instalada:** 8 armazenamentos × 308 kW = 2457 kW.
- **Barras:** 728, 733, 737, 740, 718, 720, 722, 742.
kWrated=308 
 %reserve=20 
tem que ver isso ai mas primeiro to testando com kWhrated=10000
da pra alterar nas padrao vai ser %stored=20
cada pv vai estar com seu storage a principio 
armazenmento central  
- A potência em kW será igual à soma das potências dos PVs.
- **Potência instalada:** 2457 kW.
- **Barras:** 709
kWrated=308 
 %reserve=20 
tem que ver isso ai mas primeiro to testando com kWhrated=10000
da pra alterar nas padrao vai ser %stored=20
cada pv vai estar com seu storage a principio 
## Parte III: Microrrede e ilhamento

- Definir qual trecho do circuito vira a microrrede e onde fica o ponto de abertura.
- Ilhamento com BESS central e com BESS distribuído.
- **Cenários de ilhamento:** ver com a prof por euqnato to fazendo 24 comecnado 0 sem estar conectado na grid, entao %stored ta em 100%.
- **Métrica:** tempo de sobrevivência .
DSSText.Command = 'Open Line.L27 Term=1'   # ILHAMENTO
New Line.L27    Phases=3 Bus1=730.1.2.3  Bus2=709.1.2.3
ILHA = barras afetadas  {'708','732','733','734','737','738','710','735','736','711','740','741'}
barras com pv e que sao afetadas , 733, 737, 740, , , , 
barras com storage distribuido 733, 737, 740, , , ,
barra com storage central  709 
lembrar de colocar

New InvControl.StoCtrl DERList=[Storage.mystorage PVSystem.myPV] mode=GFM

! Enables the storage device (fully charged) to operate as grid forming inverter
remains like that for 6 hours

edit storage.mystorage State = Discharging ControlMode = GFM

# carga (kW) e prioridade de corte (menor prioridade primeiro)
CARGAS_ILHA = [('S736b',42),('S741c',42),('S732c',42),('S734c',42),('S735c',85),
               ('S733a',85),('S740c',85),('S738a',126),('S737a',140)]

## Corte de carga

- Dividir as cargas em industriais e residenciais.

  **Cargas industriais:**
  ```python
  ind = ['s701a', 's701b', 's701c', 's728', 's737a', 's738a']
  ```
cargas resistenciais = ('s712c', 's713c', 's714a', 's714b', 's718a', 's720c', 's722b', 's722c', 's724b', 's725b', 's727c', 's729a', 's730c', 's731b', 's732c', 's733a', 's734c', 's735c', 's736b', 's740c', 's741c', 's742a', 's742b', 's744a')
- Definir prioridade de corte (industrial fica, residencial sai).
- Cortar em etapas e medir quanto o tempo de sobrevivência aumenta em cada etapa.
- Comparar sobrevivência com e sem corte.

## Curvas de carga

**Residencial**

```dss
New LoadShape.LS_Resid npts=24 interval=1 mult=[0.45 0.40 0.37 0.35 0.35 0.40 0.55 0.65 0.60 0.50 0.45 0.45 0.50 0.48 0.45 0.45 0.50 0.65 0.85 0.95 1.00 0.95 0.80 0.60]
```

**Industrial**

```dss
New LoadShape.LS_Ind npts=24 interval=1 mult=[0.30 0.28 0.27 0.27 0.30 0.35 0.50 0.70 0.88 0.95 1.00 1.00 0.90 0.95 1.00 0.98 0.92 0.80 0.65 0.50 0.42 0.38 0.34 0.32]
```

## Curvas PV

**Irradiância**

```dss
New LoadShape.Irrad npts=24 interval=1 mult=[0 0 0 0 0 0 .1 .2 .3 .5 .8 .9 1.0 1.0 .99 .9 .7 .4 .1 0 0 0 0 0]
```

**Temperatura**

```dss
New Tshape.Temp npts=24 interval=1 temp=[25 25 25 25 25 25 25 25 35 40 45 50 60 60 55 40 35 30 25 25 25 25 25 25]
```

**Eficiência**

```dss
New XYcurve.Effic npts=4 xarray=[.1 .2 .4 1] yarray=[0.86 .9 .93 .97]
```

**Curva PvsT**

```dss
New XYcurve.PvsT npts=4 xarray=[0 25 75 100] yarray=[1.2 1 .8 .6]
```

## Estrutura

### Curvas de armazenamento

```python
DSSText.Command = 'New LoadShape.dispatch_shape interval=1 npts=24 mult=(file=curva_bess.txt)'
DSSText.Command = 'New XYCurve.Eff npts=4 xarray=[.1 .2 .4 1.0] yarray=[.86 .9 .93 1.0]'
```

---

## Parte I: Simulações

### Simulação 1

**PV false, loadmult=1**

```text
reset
Allelements
prepararcargas
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```

---

### Simulação 2

**PV false, loadmult=0.2**

```text
reset
Allelements
prepararcargas
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```

---

### Simulação 3

**PV true, loadmult=1**

```text
reset
Allelements
prepararcargas
pvpsys
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```

---

### Simulação 4

**PV true, loadmult=0.2**

```text
reset
Allelements
prepararcargas
pvpsys
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```

---

### Simulação 5

**PV true, loadmult=1, pmpp=x**

```text
reset
Allelements
prepararcargas
pvpsys
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```

## Parte II: Simulações de armazenamento

### Simulação 6

**PV true, loadmult=1, pmpp=x, Storage central**

```text
reset
Allelements
prepararcargas
pvpsys
storagecentrall
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```

---

### Simulação 7

**PV true, loadmult=1, pmpp=x, Storage distribuído**

```text
reset
Allelements
prepararcargas
pvpsys
storagedist
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```

## Parte III: Microrrede

### Simulação 8

**Microgrid, load shedding, diferentes cenários**

```text
reset
Allelements
prepararcargas
pvpsys
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```