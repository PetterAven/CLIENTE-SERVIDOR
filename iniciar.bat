:: Brayan Pedro Avendaño | Matrícula 2131120368 | Ingeniería en Software | Universidad Politécnica de Pachuca
@echo off
CLS
echo ========================================================
echo   Configurando entorno e instalando dependencias...
echo ========================================================
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ========================================================
echo   Iniciando aplicacion Flask...
echo ========================================================
python app.py
pause
