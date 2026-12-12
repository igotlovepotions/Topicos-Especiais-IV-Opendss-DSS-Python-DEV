# Definição das curvas diretamente no OpenDSS.
# Cole/execute somente nos cenários que utilizarem essas curvas.

DSSText.Command = (
    'New LoadShape.Irrad npts=24 interval=1 '
    'mult=[0 0 0 0 0 0 0.1 0.2 0.3 0.5 0.8 0.9 '
    '1.0 1.0 0.99 0.9 0.7 0.4 0.1 0 0 0 0 0]'
)

DSSText.Command = (
    'New Tshape.Temp npts=24 interval=1 '
    'temp=[25 25 25 25 25 25 25 25 35 40 45 50 '
    '60 60 55 40 35 30 25 25 25 25 25 25]'
)

DSSText.Command = (
    'New LoadShape.dispatch_shape npts=24 interval=1 '
    'mult=[0 0 0 0 0 0 0 0 0 0 -0.650 -0.850 -1 '
    '-0.97 -0.977 -0.93 -0.496 0 0.75 0.875 0.875 '
    '0.875 0.875 0.875]'
)

DSSText.Command = (
    'New LoadShape.resd_loadshape npts=24 interval=1 '
    'mult=[0.45 0.40 0.37 0.35 0.35 0.40 0.55 0.65 '
    '0.60 0.50 0.45 0.45 0.50 0.48 0.45 0.45 0.50 '
    '0.65 0.85 0.95 1.00 0.95 0.80 0.60]'
)

DSSText.Command = (
    'New LoadShape.ind_loadshape npts=24 interval=1 '
    'mult=[0.30 0.28 0.27 0.27 0.30 0.35 0.50 0.70 '
    '0.88 0.95 1.00 1.00 0.90 0.95 1.00 0.98 0.92 '
    '0.80 0.65 0.50 0.42 0.38 0.34 0.32]'
)

DSSText.Command = (
    'New XYcurve.PvsT npts=4 xarray=[0 25 75 100] '
    'yarray=[1.2 1 0.8 0.6]'
)
DSSText.Command = (
    'New XYcurve.Effic npts=4 xarray=[0.1 0.2 0.4 1] '
    'yarray=[0.86 0.9 0.93 0.97]'
)

# Mantida a classificação de cargas do arquivo original.
# Confira se a lista corresponde à classificação usada no seu modelo.
cargas_industriais = [
    's701b', 's701c', 's718a', 's728', 's737a', 's738a'
]

for load in DSSCircuit.Loads.AllNames:
    DSSCircuit.SetActiveElement(f'Load.{load}')
    if load.lower() in cargas_industriais:
        DSSCircuit.ActiveElement.Properties('daily').Val = 'ind_loadshape'
    else:
        DSSCircuit.ActiveElement.Properties('daily').Val = 'resd_loadshape'
