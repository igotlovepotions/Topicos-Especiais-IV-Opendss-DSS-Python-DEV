deu 307 e pouco pq as cargas deu 2457kw 

aumentar o kva pq se nao nao dava overload pq limitava


do storage dfeu 11kwh de fluxo reverso , isso por 8 deu 1430 pra cada storage,
o pico de fluxo foi 1948 entao deu 250 de kwarated 



20% entao comeca com 286 , pra criar o loadshape tem que tirar esse 286 do total pra rodar

12k de central nao deu ele ainda enchia, subi pra 13k

os central e distrbuido tem curvas diferentes, eu deveria ter so aumentado a potencia ao inves de ajeitar as curvas, juro

aumentei o kwrated dos distrbuidos pra ficar mais facil , esse negocio de curvas eu nao entendo bulhufas



inv controller que faz o negocio de gfm, e o storage controller faz o despacho da bateria , tem conflito nos dois? deveria entrar junto ?
pelo que entendi dentro da ilha daria problema mas cada um faz  um coisa distinta uai

controlmode
Defines the control mode for the inverter. It can be one of {GFM | GFL*}. By default it is GFL (Grid Following Inverter). Use GFM (Grid Forming Inverter) for energizing islanded microgrids, but, if the device is conencted to the grid, it is highly recommended to use GFL.

GFM control mode disables any control action set by the InvControl device.

entao realmente ele mata o invcontrol 



n sei nem de onde eh deve ser do storage central

[0, 0, 0, 0, 0, 0, 0, 0, 0, -0.191, -0.71, -1.0, -0.963, -0.955, -0.9776, -0.933, -0.585, 0.008, 0.633, 0.808 , 0.809, 0.760, 0.649,  0.512]