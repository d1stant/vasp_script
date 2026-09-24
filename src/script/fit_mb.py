#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@File    :   fit_mb.py
@Time    :   2026/04/16 20:53:55
@Author  :   Distant
@E-mail  :   2560389931@qq.com
@Version :   1.0
@Desc    :   根据不同晶格缩放因子获得的能量, 拟合MB方程, 获取最终的晶格参数(能量最低的点)
"""

import math
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from numpy import ndarray

PARENT_PATH = Path(os.getcwd())


@dataclass
class EnergyData:
    dir_name: str
    scaling_factor: str
    energy: str

    def to_dic(self) -> dict[str, Any]:
        return {
            "dir_name": self.dir_name,
            "scaling_factor": float(self.scaling_factor),
            "energy": float(self.energy),
        }


def read_energy() -> list[EnergyData]:
    results: list[EnergyData] = []
    dirs: list[Path] = [i for i in PARENT_PATH.glob("*") if i.is_dir()]
    for i in dirs:
        outcar: Path = i / "OUTCAR"
        poscar: Path = i / "POSCAR"
        if not outcar.exists():
            continue
        dir_name: str = i.name
        # 读取缩放系数
        with open(poscar, "r", encoding="utf-8") as f:
            scaling_factor: str = f.readlines()[1].strip()
        # 读取能量
        with open(outcar, "r", encoding="utf-8") as f:
            text: str = f.read()
        energy_list: list[Any] = re.findall("sigma->0.*=(.*?)\n", text)
        if energy_list:
            energy = energy_list[-1].strip()
            results.append(EnergyData(dir_name, scaling_factor, energy))
        else:
            print(f"未找到能量: {i}")
    sorted_result: list[EnergyData] = sorted(
        results, key=lambda x: float(x.scaling_factor)
    )
    for i in sorted_result:
        print(f"{i.dir_name}, 晶格缩放因子: {i.scaling_factor}, 能量: {i.energy}")
    return sorted_result


def fit_mb(energy_list):
    scaling_factors = np.array([float(i.scaling_factor) for i in energy_list])
    energies: ndarray[tuple[Any, ...], np.dtype[Any]] = np.array(
        [float(i.energy) for i in energy_list]
    )
    lattice_parameter: ndarray[tuple[Any, ...], np.dtype[np.float64]] = (
        scaling_factors * 2.8664
    ) ** (-2)
    eos_coeffs: ndarray[tuple[Any, ...], np.dtype[np.float64]] = np.polyfit(
        lattice_parameter, energies, 3
    )  # 拟合状态方程获取系数
    # 解包获取各个系数 y(x) = c0 + c1 * x + c2 * x**2 + c3 * x**3
    # c0: np.float64 = eos_coeffs[3]
    c1: np.float64 = eos_coeffs[2]
    c2: np.float64 = eos_coeffs[1]
    c3: np.float64 = eos_coeffs[0]
    # 能量极小值点
    equilibrium_x: float = (math.sqrt(4 * c2**2 - 12 * c1 * c3) - 2 * c2) / (6 * c3)
    final_lattice_parameter: float = 1 / math.sqrt(equilibrium_x)
    print(f"最终晶格参数为: {final_lattice_parameter}")


def main():
    energy_list: list[EnergyData] = read_energy()
    fit_mb(energy_list)


if __name__ == "__main__":
    main()
