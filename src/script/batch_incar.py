# 批量修改INCAR中的某一个参数, 并生成计算输入目录
import shutil
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path


def generate_dir(
    init_path: Path, param: str, start: str, end: str, step: str, precision: int = 2
) -> list[Path]:
    new_paths: list[Path] = []
    d_start = Decimal(start)
    d_end = Decimal(end)
    d_step = Decimal(step)
    quantize_str: str = "0." + "0" * precision
    current: Decimal = d_start
    while current <= d_end:
        folder_name: str = f"{init_path.stem}-{param}-{current.quantize(Decimal(quantize_str), rounding=ROUND_HALF_UP)}"
        new_path: Path = init_path.parent / folder_name
        shutil.copytree(init_path, new_path, dirs_exist_ok=True)
        new_paths.append(new_path)
        current += d_step
        print(f"生成目录: {new_path}")
    return new_paths


def modify_incar(p: Path):
    incar_path: Path = p / "INCAR"
    key: str = p.name.split("-")[1]
    value: str = p.name.split("-")[2]
    with open(incar_path, "r", encoding="utf-8") as f:
        lines: list[str] = f.readlines()
    for idx, i in enumerate(lines):
        if key in i:
            new_i: str = f"{key} = {value}\n"
            lines[idx] = new_i
            break
    with open(incar_path, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(f"修改INCAR: {incar_path}")


def main():
    init_path = Path("E:/Desktop/script_test/EtOH")
    param = "SIGMA"
    start = "0.01"
    end = "0.10"
    step = "0.01"

    dirs: list[Path] = generate_dir(init_path, param, start, end, step)
    for p in dirs:
        modify_incar(p)


if __name__ == "__main__":
    main()
