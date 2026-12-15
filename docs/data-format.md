<!-- 事实源：docs/data-format.md。包内副本由 tools/build_docs.py 复制，请勿手改。 -->

# Asterura 数据格式

本文件说明字母/数字与标点/符号的数据结构、线段编号、CSV 字段和坐标算法。安装与使用说明见仓库根目录或发布包同目录的 README。

## 1. 线段编号

```
            V0 ──────1────── V1
           ╱                    ╲
          6    7          8      2
         ╱       ╲        ╱       ╲
        V5 ──12──── C ────9────── V2
         ╲       ╱        ╲       ╱
          5   11          10     3
           ╲                    ╱
            V4 ──────4────── V3
```

**1–6 是边**（顶点之间的连线，按 V0→V1→…→V5 的顺序，屏幕上看是顺时针）：

| 编号 | 起点 | 终点 |
|---|---|---|
| 1 | V0（左上） | V1（右上） |
| 2 | V1 | V2（右） |
| 3 | V2 | V3（右下） |
| 4 | V3 | V4（左下） |
| 5 | V4 | V5（左） |
| 6 | V5 | V0 |

**7–12 是辐条**（顶点 → 圆心 C）：`7=V0`、`8=V1`、`9=V2`、`10=V3`、`11=V4`、`12=V5`。

顶点编号固定：V0 左上、V1 右上、V2 右、V3 右下、V4 左下、V5 左。在单位坐标里 Vk 的角度是 **120° − 60°·k**；V0→V1→…→V5 在屏幕上看是顺时针。

## 2. CSV 结构

```csv
char,category,edge_ids,edge_count,mask,mask_binary
A,upper,1 2 3 5 6 9,6,311,0b000100110111
B,upper,1 2 3 4 5 6 7 9 11,9,1407,0b010101111111
C,upper,1 4 5 6,4,57,0b000000111001
a,lower,4 10 11,3,1544,0b011000001000
0,digit,1 2 3 4 5 6 8 11,9,1215,0b010010111111
```

| 字段 | 含义 |
|---|---|
| `char` | 字符本身（大写、小写、数字） |
| `category` | `upper` / `lower` / `digit` |
| `edge_ids` | 被点亮的线段编号，**空格分隔**，升序，范围 1–12 |
| `edge_count` | 线段数量（等于 `edge_ids` 的个数） |
| `mask` | 12 位整数掩码，见下节 |
| `mask_binary` | 同一个掩码的二进制写法，固定 12 位，便于肉眼核对 |

一共 **62 行数据**（表头之外），按 A–Z、a–z、0–9 排列。

## 3. 掩码怎么算

第 `i` 号线段对应二进制的第 `i-1` 位（最低位是 1 号线段）：

```
mask = Σ 2^(i-1)        （对每个被点亮的 i）
```

以 `A` 为例：`1 2 3 5 6 9`

```
2^0 + 2^1 + 2^2 + 2^4 + 2^5 + 2^8
= 1 + 2 + 4 + 16 + 32 + 256
= 311  →  0b000100110111
```

反过来，从 `mask` 还原线段：`i` 号线段亮着 ⇔ `(mask >> (i-1)) & 1 == 1`。

## 4. 坐标：怎么把一行 CSV 画出来

在单位坐标系里（圆心 `(0,0)`，外接圆半径 1，**y 轴向上**）：

```
Vk = ( cos(120° - 60°·k),  sin(120° - 60°·k) )     k = 0..5
C  = (0, 0)
```

- 线段 1–6：第 i 条边 = `V[i-1] → V[i mod 6]`
- 线段 7–12：第 i 条辐条 = `V[i-7] → C`

屏幕坐标是 y 向下的，绘制时把 y 取反（或整体缩放后平移）。

### Python

```python
import math

def segments(edge_ids):
    """返回 [(起点, 终点), ...]，单位坐标，y 向上"""
    V = [(math.cos(math.radians(120 - 60 * k)),
          math.sin(math.radians(120 - 60 * k))) for k in range(6)]
    out = []
    for i in edge_ids:
        if 1 <= i <= 6:
            out.append((V[i - 1], V[i % 6]))
        else:                       # 7..12
            out.append((V[i - 7], (0.0, 0.0)))
    return out

# 用法：读 CSV 的一行
# ids = [int(x) for x in row["edge_ids"].split()]
# for a, b in segments(ids): 画线(a, b)
```

### JavaScript

```js
function segments(edgeIds) {
  const V = Array.from({ length: 6 }, (_, k) => {
    const a = ((120 - 60 * k) * Math.PI) / 180;
    return [Math.cos(a), Math.sin(a)];
  });
  return edgeIds.map((i) =>
    i >= 1 && i <= 6
      ? [V[i - 1], V[i % 6]]
      : [V[i - 7], [0, 0]]
  );
}
```

### 直接生成 SVG

```python
def to_svg(edge_ids, size=200):
    def px(p):  # 单位坐标 → 画布坐标（y 翻转），四周留 15% 边距
        return (size / 2 + p[0] * size * 0.42,
                size / 2 - p[1] * size * 0.42)
    lines = []
    for a, b in segments(edge_ids):
        (x1, y1), (x2, y2) = px(a), px(b)
        lines.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" '
                     f'x2="{x2:.2f}" y2="{y2:.2f}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="0 0 {size} {size}"><g stroke="#111" stroke-width="2" '
            f'stroke-linecap="round">' + "".join(lines) + "</g></svg>")
```

## 5. 数据校验

当前数据集的校验结果如下：

- 62 行，`char` 无重复
- `edge_ids` 全部落在 1–12，`edge_count` 与实际个数一致
- `mask` 与 `edge_ids` 逐行重算一致，`mask_binary` 与 `mask` 一致
- **没有任何两个字形共用同一套线段**（62 个掩码互不相同）
- 线段数分布：1 笔 ×1、2 笔 ×3、3 笔 ×13、4 笔 ×20、5 笔 ×9、6 笔 ×11、7 笔 ×2、8 笔 ×2、9 笔 ×1，平均 4.45

## 6. 这套字体的已知特点

- 模板只有水平、+60°、−60° 三种方向，**没有竖直笔画、没有曲线**。所以 `T`、`K`、`1` 这类依赖竖笔的字形只能近似。
- 大小写靠**笔画组合**区分，不靠尺寸。像 `C/c`、`O/o`、`X/x`、`S/s` 这种“只差大小”的字母，区分度天然较弱。
- 自带 A–Z、a–z、0–9、56 个标点/符号与 U+0020 空格；不含重音字符。
- `f` 作上伸部；降部为 `g j p q y`。字距由全局凸包规则生成 kern（`d=0.36` 半格），没有手工逐对例外。
- 标点不参与凸包，使用固定推进；字母按墨迹居中，标点的矩形区域与相邻字母保持明确间隔。
- 词距按后一个词的首字母分档：大写 520（`0.52 em`），小写 460（`0.46 em`）。
- cmap 共 129 个映射：除原字符外，NBSP、弯引号、en/em dash、减号等先映射到现有标点，避免复制文本时缺字。

## 7. 数据来源与修改

`hex-font.csv` 是字母/数字的唯一源数据，`punct.csv` 是标点/符号的唯一源数据：

```text
char,parts,advance
```

`parts` 使用“边号.段号”，每段可再分 1/3；`advance` 是固定推进。改字形时不要直接改 TTF：

1. 用 `editor.html` 修改字母/数字，或打开 `符号编辑器.html` 修改标点/符号。
2. 导出同格式 CSV，覆盖根目录的 `hex-font.csv` / `punct.csv`。
3. 运行 `python -I -X utf8 tools/build_release.py` 重建全部字体和页面。
