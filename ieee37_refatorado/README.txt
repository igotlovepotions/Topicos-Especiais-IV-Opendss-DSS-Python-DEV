IEEE 37 BUS | ORGANIZAÇÃO DO CÓDIGO

A proposta mantém os cenários manuais, no estilo do exemplo enviado.

ARQUIVOS
00_setup.py
    Imports e inicialização do OpenDSS. Execute uma vez.

01_curvas.py
    Comandos diretos DSSText.Command para criar LoadShapes e XYcurves.
    Execute apenas nos cenários que usam essas curvas.

02_coleta.py
    Função coletar_resultados(). Apenas lê o estado atual do circuito.
    Não chama Solve(), não configura o circuito e não avança o tempo.

03_processamento.py
    Função processar_resultados(). Converte as amostras em DataFrames
    e calcula o resumo do cenário.

04_plots.py
    Funções dos gráficos individuais.

05_comparacao.py
    Função comparar_cenarios(). Recebe os resultados processados de
    dois ou mais cenários, gera gráficos comparativos e uma tabela.

06_exemplo_cenarios.py
    Exemplo de como organizar os blocos no notebook. Os comandos DSS,
    o loop e DSSSolution.Solve() ficam explícitos em cada cenário.

FLUXO
1. Execute 00_setup.py.
2. Execute os arquivos de funções (02 a 05).
3. Em cada cenário, compile e configure o circuito manualmente.
4. Faça o loop do cenário no próprio bloco, chamando DSSSolution.Solve().
5. Depois de cada Solve(), chame coletar_resultados() para guardar aquele
   ponto de operação na lista de amostras.
6. Ao terminar o cenário, chame processar_resultados().
7. Compare os resultados com comparar_cenarios().

IMPORTANTE
- A função coletar_resultados() não executa simulações.
- O loop de 24 horas está no bloco do cenário, não em uma função.
- Para snapshot, basta executar DSSSolution.Solve() uma vez e coletar
  uma amostra.
- A coleta de correntes usa a corrente máxima do primeiro terminal do
  elemento, dividida por NormalAmps. Confirme se essa métrica é a mesma
  que você deseja usar para transformadores no seu modelo.
- A lista de cargas industriais foi mantida igual à do arquivo recebido.
  Confira a classificação antes de usar.
- Os valores de tensão padrão permanecem 0.93 e 1.05 pu.
