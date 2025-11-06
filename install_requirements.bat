@echo off
echo Installing Python packages from requirements.txt...
python -m pip install --upgrade pip
python -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 (
  echo Installation failed. Run the command manually: python -m pip install -r "%~dp0requirements.txt"
  pause
) else (
  echo Installation complete.
)
