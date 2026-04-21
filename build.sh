#!/usr/bin/env bash
# ============================================================
#  build.sh — Génère l'exécutable avec PyInstaller
#  macOS / Linux
# ============================================================
set -e

echo "[1/3] Installation des dépendances..."
pip install PyQt6 PyMuPDF Pillow pyinstaller --quiet

echo "[2/3] Nettoyage des anciens fichiers de build..."
rm -rf build dist

echo "[3/3] Construction de l'exécutable..."
pyinstaller pdf_signer.spec

echo ""
echo "============================================================"
echo " Build terminé !"
echo " Exécutable : dist/SignaturePDF/SignaturePDF"
echo "============================================================"
