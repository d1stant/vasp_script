#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@File    :   parse_outcar.py
@Time    :   2026/04/16 16:33:05
@Author  :   Distant
@E-mail  :   2560389931@qq.com
@Version :   1.0
@Desc    :   解析OUTCAR OSZICAR提取数据
"""

import os
import re
from pathlib import Path
from typing import Any

OUTCAR_DATA: str = ""
OSZICAR_DATA: str = ""


def is_finished() -> bool:
    """判断是否计算结束

    Returns:
        bool: 正确结束返回True
    """
    if "General timing and accounting informations for this job" not in OUTCAR_DATA:
        print("计算未正常结束")
        return False
    print("计算正常结束")
    if (
        "reached required accuracy - stopping structural energy minimisation"
        not in OUTCAR_DATA
    ):
        print("计算未收敛(尝试提取数据)")
    else:
        print("计算收敛, 开始提取数据")
    return True


def _re_outcar_extract(pattern: str) -> list[Any]:
    result: list[Any] = re.findall(pattern, OUTCAR_DATA)
    return result


def _re_oszicar_extract(pattern: str) -> list[Any]:
    result: list[Any] = re.findall(pattern, OSZICAR_DATA)
    return result


def elapsed_time():
    result: list[Any] = _re_outcar_extract(r"Elapsed time \(sec\):(.*?)\n")
    if result:
        seconds: float = float(result[-1].strip())
        minutes: float = seconds / 60
        hours: float = seconds / 3600
        print(f"耗时: {seconds:.4f} 秒; {minutes:.4f} 分钟; {hours:.4f} 小时")


def energy() -> None:
    """获取计算完的能量"""
    result: list[str] = _re_outcar_extract(
        r"energy without entropy =(.*?)energy\(sigma->0\) =(.*?)\n"
    )
    if result:
        print(f"Energy without entropy: {result[-1][0].strip()}")
        print(f"Energy sigma -> 0: {result[-1][-1].strip()}")


def kpoints() -> None:
    """获取K点个数"""
    result: list[str] = _re_outcar_extract("Found (.*?) irreducible k-points")
    if result:
        print(f"K点个数: {result[-1].strip()}")


def fermi_energy() -> None:
    """获取费米能级"""
    result: list[str] = _re_outcar_extract("Fermi energy: (.*?)\n")
    if result:
        print(f"费米能级: {result[-1].strip()}")


def ionic() -> None:
    """计算离子步数"""
    result: list[str] = re.findall("energy  without entropy= (.*?)energy", OUTCAR_DATA)
    print(f"离子步: {len(result)} 步")


def magnetic() -> None:
    """获取磁矩"""
    result: list[str] = _re_oszicar_extract(r"mag=(.*?)\n")
    if result:
        print(f"磁矩: {result[-1].strip()}")


def main() -> None:
    # 加载OUTCAR OSZICAR文件
    global OUTCAR_DATA, OSZICAR_DATA
    outcar: Path = Path(os.getcwd()) / "OUTCAR"
    oszicar: Path = Path(os.getcwd()) / "OSZICAR"
    if not outcar.exists():
        print("OUTCAR文件不存在")
        return
    if not oszicar.exists():
        print("OSZICAR文件不存在")
        return
    with open(outcar, "r", encoding="utf-8") as f:
        OUTCAR_DATA = f.read()
    with open(oszicar, "r", encoding="utf-8") as f:
        OSZICAR_DATA = f.read()
    # 检测计算是否正常结束
    if not is_finished():
        return
    # 读取数据
    elapsed_time()
    energy()  # 能量
    kpoints()  # K点个数
    fermi_energy()  # 费米能级
    ionic()  # 离子步计数
    magnetic()  # 磁矩


if __name__ == "__main__":
    main()
