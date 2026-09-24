# vasp_script

VASP 计算流程中常用的一组辅助脚本：拼接 POTCAR、清理计算目录、提取 OUTCAR/OSZICAR 结果、拟合状态方程求平衡晶格参数。

所有脚本都是**独立可执行文件**，没有统一的命令行入口，直接 `uv run python <脚本路径>` 运行即可。

## 环境要求

- Python >= 3.12
- [uv](https://docs.astral.sh/uv/)（依赖管理）
- numpy >= 2.4.4

## 安装

```bash
uv sync
```

## 脚本一览

| 脚本 | 作用 | 运行目录 |
| --- | --- | --- |
| `src/script/generate_potcar.py` | 按 POSCAR 的元素顺序拼接 POTCAR | 任意 |
| `src/script/get_result.py` | 解析 OUTCAR / OSZICAR，打印能量、费米能级、磁矩等 | 单个计算目录 |
| `src/script/only_ikpp.py` | 清理计算产物，只保留 INCAR/KPOINTS/POSCAR/POTCAR | 单个计算目录 |
| `src/script/fit_mb.py` | 由一组不同晶格缩放因子的能量拟合状态方程 | 批量计算的父目录 |

---

### generate_potcar.py

根据 POSCAR 第 6 行的元素顺序，从赝势库中依次取出各元素的 `POTCAR` 并拼接成一个完整的 `POTCAR`。

```bash
uv run python src/script/generate_potcar.py <初始计算文件夹> <赝势库路径>
```

- `<初始计算文件夹>`：内含 `POSCAR`，支持相对路径。
- `<赝势库路径>`：其下按元素名分子目录，例如 `<赝势库>/Fe/POTCAR`。若使用官方 potpaw 压缩包，解压后的目录名类似 `potpaw_PBE.54/Fe/POTCAR`。

行为说明：

- 元素顺序严格按 POSCAR 中的顺序，与 VASP 的要求一致。
- 已存在的 `POTCAR` 会先被删除再重新生成。
- 同时会为每个元素单独保留一份 `POTCAR_<元素>` 副本，便于检查。这些副本不会被 `only_ikpp.py` 清理，需要手动删除。

```text
生成POTCAR成功
```

若提示 `POSCAR不存在`、`雁势文件夹不存在` 或 `<元素>的POTCAR不存在`，脚本直接返回且不会写出 `POTCAR`。

> 注意：本脚本假设 POSCAR 是带元素符号行（第 6 行为元素名）的格式。若使用不含元素符号的 VASP4 格式 POSCAR，第 6 行是原子数，脚本会把数字当成元素名而报错。

### get_result.py

统计单个计算目录的结果。读取当前目录下的 `OUTCAR` 与 `OSZICAR`，先判断计算是否正常结束，再逐项提取数据。

```bash
cd <计算目录>
uv run python .../src/script/get_result.py
```

输出内容：

- **结束状态**：`OUTCAR` 中是否出现 `General timing and accounting informations for this job`；据此判断计算是否跑完。
- **收敛状态**：是否出现 `reached required accuracy - stopping structural energy minimisation`。未收敛时只提示，仍会尝试提取数据。
- **耗时**：`Elapsed time (sec)`，同时换算为分钟、小时。
- **能量**：`energy without entropy` 与 `energy(sigma->0)`。
- **K 点个数**：`Found N irreducible k-points`。
- **费米能级**：`Fermi energy`。
- **离子步**：`energy without entropy=` 出现的次数。
- **磁矩**：`OSZICAR` 中最后一个 `mag=` 的值。

```text
计算正常结束
计算收敛, 开始提取数据
耗时: 1234.5678 秒; 20.5761 分钟; 0.3429 小时
Energy without entropy: -10.12345678
Energy sigma -> 0: -10.12345678
K点个数: 56
费米能级: 2.3456
离子步: 12 步
磁矩: 0.0000
```

若当前目录缺少 `OUTCAR` 或 `OSZICAR`，脚本会提示并退出。脚本按 UTF-8 读取文件，若 VASP 输出中存在非 UTF-8 字符（如某些注释行），可能读取失败。

### only_ikpp.py

清理当前目录，**只保留** `INCAR`、`KPOINTS`、`POSCAR`、`POTCAR` 四个输入文件。

```bash
cd <计算目录>
uv run python .../src/script/only_ikpp.py
```

被删除的文件（白名单式硬编码）：`STOPCAR`、`stout`、`IBZKPT`、`CONTCAR`、`CHGCAR`、`CHG`、`WAVECAR`、`TMPCAR`、`EIGENVAL`、`DOSCAR`、`PROCAR`、`OSZICAR`、`PCDAT`、`XDATCAR`、`LOCPOT`、`ELFCAR`、`PROOUT`、`OUTCAR`、`REPORT`、`vaspout.h5`、`vasprun.xml`。

```text
只保留: INCAR KPOINTS POSCAR POTCAR
删除: OUTCAR
删除: OSZICAR
```

> 注意：删除**仅作用于当前工作目录**，且不可恢复。只会删除上表列出的文件名，其余文件（包括 `POTCAR_<元素>` 副本和自定义脚本）不受影响。

### fit_mb.py

对一组"只改变晶格缩放因子、其余设置相同"的批量计算，用三次多项式拟合能量—体积关系，求出能量最低点对应的平衡晶格参数。

```bash
cd <批量计算父目录>
uv run python .../src/script/fit_mb.py
```

目录要求：父目录下每个子目录为一个计算，每个子目录内需有 `OUTCAR` 和 `POSCAR`。

- **缩放因子**取自各子目录 `POSCAR` 的第 2 行。
- **能量**取自各子目录 `OUTCAR` 中最后一次 `sigma->0` 对应的值。

脚本会按缩放因子排序打印所有数据点：

```text
Fe-0.96, 晶格缩放因子: 0.96, 能量: -10.12345678
Fe-0.98, 晶格缩放因子: 0.98, 能量: -10.13000000
Fe-1.00, 晶格缩放因子: 1.00, 能量: -10.12800000
最终晶格参数为: 2.8551234567
```

**实现细节与注意事项：**

- 拟合变量为 `x = 1/a²`，其中 `a = 缩放因子 × 2.8664`。这里的 `2.8664` 是**硬编码**的基准晶格常数，按具体体系修改源码后才能用于其他材料。
- 状态方程用 `numpy.polyfit` 三次拟合，再对 `c1·x + c2·x² + c3·x³` 求导取正根，最后 `a = 1/√x`。
- 三次拟合至少需要 4 个数据点，否则 `polyfit` 会给出 RankWarning 且结果不可靠。建议 5~7 个点，缩放因子在预期平衡值附近对称分布。
- 任一子目录缺失 `OUTCAR` 会被跳过并打印 `未找到能量`；缺 `POSCAR` 则直接报错。

## 典型工作流

以"变晶格常数求平衡体积"为例：

```bash
# 1. 准备初始目录，内含 INCAR / KPOINTS / POSCAR
# 2. 生成 POTCAR
uv run python src/script/generate_potcar.py ./Fe-init /path/to/potpaw_PBE.54

# 3. 批量复制出不同缩放因子的计算目录（缩放因子写在 POSCAR 第 2 行），逐个提交计算

# 4. 汇总结果：在父目录下运行拟合
uv run python src/script/fit_mb.py

# 5. 用得到的平衡晶格参数重建 POSCAR，重新生成 POTCAR 后做正式计算
```

检查单个计算是否跑完、结果如何：

```bash
cd Fe-1.00
uv run python .../src/script/get_result.py
```

## 目录结构

```text
vasp_script/
├── pyproject.toml          # 项目与依赖定义
├── uv.lock                 # 锁定依赖版本
├── .python-version
└── src/
    └── script/
        ├── generate_potcar.py   # 拼接 POTCAR
        ├── get_result.py        # 提取计算结果
        ├── only_ikpp.py         # 清理计算目录
        └── fit_mb.py            # 拟合状态方程
```

## 相关

若在 Claude Code 中使用，全局 skill `vasp-init`（初始化计算目录、生成 POTCAR）与 `vasp-kptest`（K 点收敛测试分析出图）覆盖了本仓库部分脚本的同类需求，可按需配合使用。
