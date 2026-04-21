@echo off
REM ============================================================
REM  build.bat — Génère l'exécutable Windows avec PyInstaller
REM ============================================================

echo [1/3] Installation des dependances...
pip install PyQt6 PyMuPDF Pillow pyinstaller --quiet

echo [2/3] Nettoyage des anciens fichiers de build...
if exist build   rmdir /s /q build
if exist dist    rmdir /s /q dist

echo [3/3] Construction de l'executable...
pyinstaller  pdf_signer.spec

echo.
echo ============================================================
echo  Build termine !
echo  Executable : dist\SignaturePDF\SignaturePDF.exe
echo ============================================================
pause
