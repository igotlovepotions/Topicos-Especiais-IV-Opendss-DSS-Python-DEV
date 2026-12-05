@echo off
cd /d "%~dp0"

if exist resultadospy rmdir /s /q resultadospy
mkdir resultadospy

if exist resultadosstand rmdir /s /q resultadosstand
mkdir resultadosstand

if not exist results mkdir results

for %%N in (1 2 3 4 5 5.1 6 7 8 9 10) do mkdir "results\%%N"

echo Sumiu
pause