#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@File    :   generate_potcar.py
@Time    :   2026/04/16 15:55:18
@Author  :   Distant
@E-mail  :   2560389931@qq.com
@Version :   1.0
@Desc    :   根据POSCAR自动生成POTCAR
"""

import argparse
import shutil
from dataclasses import dataclass
from pathlib import Path


@dataclass
class InputParams:
    """
    init_path: 初始计算文件夹路径, 支持相对路径
    potpaw_path: 雁势文件夹路径

    absolute_path: 初始计算文件夹的绝对路径
    absolute_potpaw_path: 雁势文件夹的绝对路径
    """

    init_path: str
    potpaw_path: str

    def __post_init__(self):
        self.absolute_path: Path = Path(self.init_path).absolute()
        self.absolute_potpaw_path: Path = Path(self.potpaw_path).absolute()


def parse_args() -> InputParams:
    """解析输入参数

    Returns:
        InputParams: 格式化输入参数
    """
    parser = argparse.ArgumentParser(
        description="批量生成计算目录, 并修改POSCAR的晶格缩放因子或晶格矢量"
    )
    parser.add_argument("init_path", help="初始计算文件夹")
    parser.add_argument("potpaw_path", help="雁势文件夹路径")
    args: argparse.Namespace = parser.parse_args()
    return InputParams(args.init_path, args.potpaw_path)


def generate_potcar(params: InputParams) -> None:
    if not (params.absolute_path / "POSCAR").exists():
        print("POSCAR不存在")
        return
    if not params.absolute_potpaw_path.exists():
        print("雁势文件夹不存在")
        return
    # 清理旧文件
    (params.absolute_path / "POTCAR").unlink(missing_ok=True)
    # 读取POSCAR
    with open(params.absolute_path / "POSCAR", "r", encoding="utf-8") as f:
        poscar: list[str] = f.readlines()
    elements: list[str] = [i.strip() for i in poscar[5].split(" ") if i.strip()]
    elements_path: list[Path] = []
    for element in elements:
        element_potcar_path: Path = params.absolute_potpaw_path / element / "POTCAR"
        if not element_potcar_path.exists():
            print(f"{element}的POTCAR不存在")
            return
        shutil.copy(element_potcar_path, params.absolute_path / f"POTCAR_{element}")
        elements_path.append(element_potcar_path)
    for element_path in elements_path:
        with open(params.absolute_path / "POTCAR", "a", encoding="utf-8") as f:
            with open(element_path, "r", encoding="utf-8") as f_element:
                f.write(f_element.read())
    print("生成POTCAR成功")


def main() -> None:
    params: InputParams = parse_args()
    generate_potcar(params)


if __name__ == "__main__":
    main()
