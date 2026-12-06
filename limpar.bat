@echo off
cd /d "%~dp0"

echo Cleaning previous results...

if exist resultadospy rmdir /s /q resultadospy
if exist resultadosstand rmdir /s /q resultadosstand

mkdir resultadospy
mkdir resultadosstand

for %%N in (01 02 03 04 05 05_1 06 07 08 09 10 11 12 13) do (
    mkdir "resultadospy\scenario_%%N"
    mkdir "resultadosstand\scenario_%%N"
)

echo.
echo Results directories created successfully.
pause