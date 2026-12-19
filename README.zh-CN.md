# GLB 尺寸验收

[![CI](https://github.com/LeeJUNhao791/glb-dimension-check/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/LeeJUNhao791/glb-dimension-check/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/LeeJUNhao791/glb-dimension-check)](https://github.com/LeeJUNhao791/glb-dimension-check/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

按毫米读取静态 GLB 编码的真实世界尺寸，将场景的 X、Y、Z 轴跨度与参考尺寸比较，
在 Web 3D 或 AR 交付前及时发现导出单位和轴顺序错误。

Static GLB dimension checker. Reads scene X, Y, and Z extents and compares them
in millimeters against your expected reference dimensions.

[English](README.md) · [在线试用](https://leejunhao791.github.io/glb-dimension-check/) · [本地运行](#浏览器演示) · [运行命令行](#快速开始)

| 尺寸正确 · PASS | 1000 倍比例错误 · FAIL |
| --- | --- |
| ![120 × 80 × 40 mm 样例的 PASS 验收卡](examples/correct.svg) | ![导出比例为预期 1000 倍的 GLB 样例的 FAIL 验收卡](examples/1000x-too-large.svg) |

## 浏览器演示

在仓库根目录运行 `python -m http.server 8000 --bind 127.0.0.1`，再打开
[本地页面](http://127.0.0.1:8000/)。点击 **Pass example** 或
**1000× scale error**，可默认按 `120 × 80 × 40 mm` 参考尺寸和每轴 `0.1 mm`
容差检查内置模型。检查自己的静态 GLB 时，将其拖入文件区或点击选择。
可手动填写预期 X/Y/Z 尺寸和容差（单位为毫米），也可点击
**Import expected.json** 从 [JSON 预期尺寸文件](#对照-json-预期文件检查)
载入并继续编辑。文件省略容差时默认使用每轴 `0.1 mm`；导入成功后，内置样例也会
使用表单中的当前值。点击 **Check dimensions** 执行检查。无论结果为 PASS 还是
FAIL，均可点击 **Download SVG** 保存验收卡，或点击 **Download JSON** 保存与
命令行输出结构一致的检查报告。

网页演示使用 Pyodide 在浏览器内运行同一份 Python 检查器。首次导入或检查会从
jsDelivr 加载 Python 运行时，你选择的本地文件始终留在浏览器中。如需纯离线检查、
仅测量报告或依赖退出码的自动化流程，请使用下面的[命令行工具](#快速开始)。

如需用命令行复核浏览器结果，可在仓库根目录分别运行以下两条命令，并与网页下载的
卡片比对。第二条命令会返回退出码 `1`，但仍会写出 FAIL 卡片。

```sh
python scripts/check_glb.py examples/correct.glb --expect examples/expected.json --svg pass.svg
python scripts/check_glb.py examples/1000x-too-large.glb --expect examples/expected.json --svg fail.svg
```

如需通过 GitHub Pages 发布该静态演示页，请在 **Settings → Pages** 中选择
**Deploy from a branch**，然后指定包含演示页的分支及其 **/(root)** 目录。
页面全程使用相对路径，无需构建步骤。

### Hammond 1590B 浏览器检查

在线演示以 GLB X/Y/Z 轴顺序的 **112.4 × 60.5 × 31.0 mm** 和每轴 **0.1 mm**
容差检查了 Hammond 1590B 外壳。正常导出检查通过；1000 倍比例对照样本检查失败，
并提示操作者核对导出单位。两张验收卡 SVG 均由浏览器直接导出。
[原厂尺寸图纸](https://www.hammfg.com/files/parts/pdf/1590B.pdf)

[正常导出 · PASS](examples/hammond-1590b-pass.svg) · [1000 倍比例对照 · FAIL](examples/hammond-1590b-1000x-fail.svg)

## 快速开始

如需查看分别运行尺寸检查与 STL 拓扑拉取请求门禁的公开机械零件案例，请参阅
[RB-001 加筋支架](examples/meshassert-ribbed-bracket/README.md)（英文）。

需要 Python 3.8 或更新版本。脚本仅依赖 Python 标准库，无需安装第三方包。

```sh
python scripts/check_glb.py examples/correct.glb --expected-mm 120 80 40
```

`--expected-mm X Y Z` 需按场景轴顺序传入。当三轴偏差均落在 `--tolerance-mm`
（默认每轴 `0.1 mm`）内时判定通过。JSON 报告输出到标准输出，包含实测尺寸、预期尺寸
与带符号的毫米偏差；仅传入 GLB 路径时进入仅测量模式。

| 退出码 | 含义 |
| --- | --- |
| `0` | `pass`（验收通过）或 `measured`（仅测量） |
| `1` | `fail`。至少有一轴超出容差。 |
| `2` | 不支持的输入、无效几何或预期文件、命令行参数错误或 SVG 写入错误。 |

## 对照 JSON 预期文件检查

复制 [examples/expected.json](examples/expected.json) 保存某个模型的预期尺寸和
容差。模板文件对应随附的 `120 × 80 × 40 mm` 示例。

```sh
python scripts/check_glb.py examples/correct.glb --expect examples/expected.json
python scripts/check_glb.py examples/1000x-too-large.glb --expect examples/expected.json --svg scale-error.svg
```

请将文件保存为 UTF-8 JSON，并按 GLB 场景的 X、Y、Z 轴顺序填写 `expected_mm.x`、
`expected_mm.y` 和 `expected_mm.z`；可选的 `tolerance_mm` 为三轴共用的单轴容差，
默认 `0.1 mm`。四个字段都必须是有限、非负的 JSON 数字（不接受数字字符串）。
CLI 会拒绝未知字段，并将错误详情打印到标准错误后返回退出码 `2`。

`--expect PATH` 可单独使用，也可搭配 `--svg PATH` 使用；同时传入 `--expected-mm`
或 `--tolerance-mm` 会触发命令行参数错误。尺寸不符时仍返回退出码 `1`，并在指定时
写出 SVG 卡片。注意：**Download JSON**（及 CLI 输出）的检查报告包含 `status`、
`dimensions_mm`、`deviation_mm` 及失败时的 `diagnosis` 等额外字段，不能直接作为
`expected.json` 重新导入；复用参考尺寸时仅保留模板中的 `expected_mm` 与可选的
`tolerance_mm`。

## 检查自己的模型

1. 先运行 `python scripts/check_glb.py model.glb`，读取导出后 X、Y、Z 三轴的毫米尺寸。
2. 将图纸或 CAD 模型的参考尺寸映射到导出后的 GLB 轴顺序，并通过
   `--expected-mm X Y Z` 传入。

导出过程可能改变轴顺序。例如我们实测的 Hammond 1590B 外壳在 STEP 中 X/Y/Z 为
`112.4/31.0/60.5 mm`，导出为 Y 向上的 GLB 后为 `112.4/60.5/31.0 mm`。该导出使用
`--expected-mm 112.4 60.5 31.0` 和默认 `0.1 mm` 容差时检查通过。
[Hammond 1590B 图纸](https://www.hammfg.com/files/parts/pdf/1590B.pdf)

## 导出 SVG 验收卡

添加 `--svg PATH` 可在标准输出打印 JSON 的同时保存便于分享的验收卡。卡片展示 X、
Y、Z 三轴的实测值、预期值、带符号偏差与判定结果，数据源与 JSON 报告完全一致并对
数字做了显示格式化；仅测量模式下预期值与偏差栏显示为破折号 `—`。判定始终基于未
格式化的原始数值，接近容差边界时请核对 JSON 中的 `deviation_mm` 与 `status`。

请分别运行以下两条命令。第二条针对故意放大的比例错误返回退出码 `1`，并写出 FAIL
卡片。

```sh
python scripts/check_glb.py examples/correct.glb --expected-mm 120 80 40 --svg examples/correct.svg
python scripts/check_glb.py examples/1000x-too-large.glb --expected-mm 120 80 40 --svg examples/1000x-too-large.svg
```

## 排查尺寸不符

失败报告包含 `diagnosis` 对象，其中列出 `out_of_tolerance_axes` 与以下三种诊断
类型之一。检查始终按原始 X/Y/Z 轴顺序执行，诊断提示不会修改模型或交换轴顺序。

| 类型 | 排查要点 |
| --- | --- |
| `unit_scale` | 三轴的实测值与预期值之比均在 `1000` 或 `0.001` 的 `1%` 范围内。请检查导出单位是米还是毫米。 |
| `axis_permutation` | 将预期尺寸换一种轴顺序后可落在容差内。`axis_mapping` 会给出实测轴与预期轴的对应关系。请检查朝向和输入轴顺序。 |
| `axis_mismatch` | 核对列出的超差轴及其带符号偏差。单轴超差固定使用该类型。 |

```sh
python scripts/check_glb.py examples/1000x-too-large.glb --expected-mm 120 80 40
python scripts/check_glb.py examples/correct.glb --expected-mm 80 120 40
python scripts/check_glb.py examples/correct.glb --expected-mm 110 80 40
```

## 三个可复现示例

```sh
python scripts/check_glb.py examples/correct.glb --expected-mm 120 80 40
python scripts/check_glb.py examples/1000x-too-large.glb --expected-mm 120 80 40
python scripts/check_glb.py examples/measure-only.glb
```

| 示例 | 预期结果 |
| --- | --- |
| [correct.glb](examples/correct.glb) | `pass`。约 `120 × 80 × 40 mm`。 |
| [1000x-too-large.glb](examples/1000x-too-large.glb) | `fail`。父节点缩放为 `1000` 时，测得约 `120,000 × 80,000 × 40,000 mm`。 |
| [measure-only.glb](examples/measure-only.glb) | `measured`。旋转后的三角形测得约 `141.421 × 70.711 × 40 mm`。位置缓冲区中未被引用的顶点不影响结果。 |

使用 `python examples/generate.py` 可重新生成随附的示例 GLB 文件。使用
`python -B -m unittest discover -s tests -v` 运行 CLI 测试。

## 支持的输入

脚本支持使用单个内嵌二进制缓冲区和标准 float32 顶点的静态 GLB 2.0 文件。它会读取
默认场景，若未指定默认场景则读取第一个场景；应用父子节点变换（包括 `matrix` 与
`translation`/`rotation`/`scale`），并测量场景实际引用网格顶点在世界坐标轴上的范围。
旋转模型测得的轴对齐包围盒可能与图纸标注尺寸不同；float32 顶点和导出变换也会带来
微小数值误差，请按交付要求设定容差。

即使声明为必需扩展，包含 `KHR_materials_unlit` 扩展的静态 GLB 仍可正常测量。
动画、蒙皮、变形目标、压缩或量化几何，以及其他必需的 glTF 扩展均超出当前版本范围。
面对分离式 `.gltf`、OBJ、FBX、STL 或 STEP 文件时，请先导出静态 GLB 并核对导出单位。

## CI 与测试

仓库内包含两条 GitHub Actions 工作流：`.github/workflows/ci.yml` 在 Python `3.8`
与 `3.14` 上运行单元测试；`.github/workflows/ribbed-bracket.yml` 演示了针对
RB-001 加筋支架导出件的成对尺寸与拓扑门禁检查（不代表通用生产认证）。

## 作为 Agent Skill 使用

将本仓库克隆或复制到名为 `glb-dimension-check` 的技能目录，支持
[Agent Skills](https://agentskills.io/specification) 规范的客户端即可加载
[SKILL.md](SKILL.md)。可尝试让它按 X/Y/Z 顺序检查模型是否符合 `120 × 80 × 40 mm`。

单位换算遵循 [glTF 2.0 规范](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#coordinate-system-and-units)。

## 参与贡献

环境要求、验证命令和尺寸检查范围见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

[MIT](LICENSE)
