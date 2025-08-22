@echo off
setlocal

REM === Cria/usa ambiente virtual (opcional mas recomendado) ===
if not exist .venv (
  echo Criando ambiente virtual...
  py -3 -m venv .venv
)

call .venv\Scripts\activate

echo Atualizando pip e instalando dependencias...
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller

echo Gerando executavel com PyInstaller...
REM Se tiver um icone.ico, descomente a linha com --icon
pyinstaller --noconsole --onefile --name "MescladorCSV" app_gui.py
REM pyinstaller --noconsole --onefile --name "MescladorCSV" --icon "icone.ico" app_gui.py

echo.
echo Build finalizado. O executavel estara em dist\MescladorCSV.exe
pause
