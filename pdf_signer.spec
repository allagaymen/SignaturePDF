# -*- mode: python ; coding: utf-8 -*-
"""
pdf_signer.spec
---------------
PyInstaller build spec for "Signature PDF".

Usage:
    pip install pyinstaller
    pyinstaller pdf_signer.spec

Output:
    dist/SignaturePDF/          ← dossier portable (toutes plateformes)
    dist/SignaturePDF.exe       ← exécutable unique Windows (onefile=True)

Changer onefile=False si vous préférez un dossier déployable.
"""

import sys
from pathlib import Path

# Racine du projet
ROOT = Path(SPECPATH)  # noqa: F821  (variable injectée par PyInstaller)

block_cipher = None

a = Analysis(
    [str(ROOT / 'main.py')],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        # Inclure le dossier assets (signatures d'exemple)
        (str(ROOT / 'assets'), 'assets'),
    ],
    hiddenimports=[
        # PyMuPDF peut nécessiter ces imports cachés
        'fitz',
        'fitz.utils',
        # PyQt6
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'PyQt6.sip',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclure ce qui n'est pas nécessaire pour alléger l'exécutable
        'matplotlib',
        'numpy',
        'scipy',
        'pandas',
        'tkinter',
        'unittest',
        'test',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)  # noqa: F821

# --------------------------------------------------------------------------- #
# Choisissez ONE_FILE = True pour un seul .exe, False pour un dossier
# ONE_FILE = False est recommandé pour la première build (plus rapide et
# plus facile à déboguer).
# --------------------------------------------------------------------------- #
ONE_FILE = False

if ONE_FILE:
    exe = EXE(  # noqa: F821
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='SignaturePDF',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,          # Pas de fenêtre console
        disable_windowed_traceback=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        # icon='assets/icon.ico',  # Décommenter et fournir une icône .ico
    )
else:
    exe = EXE(  # noqa: F821
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name='SignaturePDF',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        console=False,
        disable_windowed_traceback=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        # icon='assets/icon.ico',  # Décommenter et fournir une icône .ico
    )

    coll = COLLECT(  # noqa: F821
        exe,
        a.binaries,
        a.zipfiles,
        a.datas,
        strip=False,
        upx=True,
        upx_exclude=[],
        name='SignaturePDF',
    )
