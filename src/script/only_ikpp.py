#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@File    :   only_ikpp.py
@Time    :   2026/04/16 18:26:55
@Author  :   Distant
@E-mail  :   2560389931@qq.com
@Version :   1.0
@Desc    :   None
"""

import os
from collections.abc import Generator
from pathlib import Path


def only_ilpp():
    print("只保留: INCAR KPOINTS POSCAR POTCAR")
    root_path = Path(os.getcwd())
    files: Generator[Path, None, None] = root_path.glob("*")
    for f in files:
        if f.name in [
            "STOPCAR",
            "stout",
            "IBZKPT",
            "CONTCAR",
            "CHGCAR",
            "CHG",
            "WAVECAR",
            "TMPCAR",
            "EIGENVAL",
            "DOSCAR",
            "PROCAR",
            "OSZICAR",
            "PCDAT",
            "XDATCAR",
            "LOCPOT",
            "ELFCAR",
            "PROOUT",
            "OUTCAR",
            "REPORT",
            "vaspout.h5",
            "vasprun.xml",
        ]:
            f.unlink(missing_ok=True)
            print(f"删除: {f.name}")


if __name__ == "__main__":
    only_ilpp()
