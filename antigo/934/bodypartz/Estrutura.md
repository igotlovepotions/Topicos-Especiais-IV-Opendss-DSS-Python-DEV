```markdown
# Guia de Simulações

---

## Parte 1 — Simulação 1
**PV false, loadmult=1**

```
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

## Parte 1 — Simulação 2
**PV false, loadmult=0.2**

```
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

## Parte 1 — Simulação 3
**PV true, loadmult=1**

```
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

## Parte 1 — Simulação 4
**PV true, loadmult=0.2**

```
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

## Parte 1 — Simulação 5
**PV true, loadmult=1, pmpp=x**

```
reset
Allelements
prepararcargas
pvpsys modificido
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```

---

## Parte 2 — Simulação 6
**PV true, loadmult=1, pmpp=x, Storage central**

```
reset
Allelements
prepararcargas
pvpsys modificicado 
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

## Parte 2 — Simulação 7
**PV true, loadmult=1, pmpp=x, Storage distribuído**

```
reset
Allelements
prepararcargas
pvpsys modifficado 
storagedist
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```

---

## Parte 3 — Simulação 8
**Microgrid, load shedding, diferentes cenários(a decidir)**

```
reset
Allelements
prepararcargas
pvpsys
storage definifndo ainda 
load sheeding 
solve
power n losses
loadpower
voltageexceptions
tranformeramps
line amps
substation
```
```