# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

root = Path(SPECPATH)
analysis = Analysis(
    [str(root / "dayflow" / "__main__.py")],
    pathex=[str(root)],
)
archive = PYZ(analysis.pure)
executable = EXE(
    archive,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="DayFlow",
    console=False,
    upx=False,
    icon=str(root / "dayflow" / "assets" / "dayflow.ico"),
)
bundle = COLLECT(executable, analysis.binaries, analysis.datas, upx=False, name="DayFlow")
