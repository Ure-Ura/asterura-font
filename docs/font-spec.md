<!-- 事实源：docs/font-spec.md。包内副本由 tools/build_docs.py 复制，请勿手改。 -->

# Asterura 字体规格

本文件记录生成 TTF 的技术事实：度量、OpenType 表、字重/光学尺寸、生产风格和已知边界。数据格式见 [data-format.md](data-format.md)。

## 1. 当前发布

- 发布版本：**{{RELEASE_VERSION}}**（字体内部版本 {{VERSION}}）。
- 生产端点/拐角风格：**Round / Round**（圆端 + 圆角）。
- 字形数：120；cmap：129。
- 字重：Light 300 / Regular 400 / Medium 500 / Bold 700 / Black 900。
- 光学尺寸：Display / Text / Micro（各自独立的 400 字重 family）。

生产风格由 `tools/asterura_common.py` 的 `Variant.stroke_style` 决定；当前 8 个变体全部为 `round`。历史 Flat/Miter、Flat/Bevel 对比不随仓库或发布包分发。

## 2. 轮廓与度量

- `unitsPerEm = 1000`。
- 大写中心线高 693，x 高 346；降部 `g j p q y` 整体下移 346。
- `f` 作上伸部；降部集合为 `g j p q y`。
- 轮廓由 12 段中心线描边后取并集生成；Round/Round 使用圆端与圆角，轮廓用多边形逼近圆弧，不含 Bézier 曲线。
- 字母按墨迹居中，左右各 30；标点使用固定推进，常规/粗体左右各 20。
- 所有标点–字母、标点–标点矩形包围盒碰撞为 0。

## 3. 垂直度量与 OpenType 表

- `hhea`、`OS/2 sTypo`、`OS/2 usWin` 统一为 **900 / -450**，`lineGap = 0`，行高 1350。
- `OS/2` 版本 4，`fsSelection` 设置 `USE_TYPO_METRICS`。
- `fsType = 0`（可安装嵌入），`achVendID = ASRA`，`usMaxContext = 2`。
- `ulUnicodeRange1 = 0x80000003`，`ulCodePageRange1 = 1`（Latin 1）。
- `Panose` 为 Latin text；`xHeight` / `capHeight` 使用实际墨迹高度。
- `name` 表包含 copyright、description、licenseDescription、sampleText；版本字符串为 `Version {{VERSION}}`。
- `gasp`：`0x000A`（grayscale + symmetric smoothing）。
- 轮廓方向：外轮廓顺时针，内孔逆时针。

## 4. 间距与字偶距

- 全局凸包间距：`d = 0.36` 半格（光学尺寸另有 0.42 / 0.46）。
- 字母/数字所有字对生成 kern；当前每个变体 **3870** 个非零对。
- 同时写入 GPOS `kern` 和 legacy `kern` 表，两者数值相同。
- 词距：大写开头 520（0.52 em），小写开头 460（0.46 em）；通过 `space + lowercase` pair 实现。
- 已知边界：8 对 `g/p` 接 `d/i/t/7/4`（`g-d`、`g-i`、`g-t`、`g-7`、`g-4`、`p-d`、`p-t`、`p-4`）的 `advance + kern` 为负；OpenType 允许，浏览器和 HarfBuzz 实测正常，旧引擎若 clamp 需单独处理。

## 5. 字重与光学尺寸

**字重家族**：typographic family 统一为 `Asterura`；Light / Medium / Black 的 legacy family 分别为 `Asterura Light` / `Asterura Medium` / `Asterura Black`，Regular / Bold 属于 `Asterura`。

| 变体 | family | 笔画 | margin | d | 词距（大写/小写） | 用途 |
|---|---|---:|---:|---:|---|---|
| Light | `Asterura Light` | 28 | 30 | 0.36 | 520 / 460 | 细体，小字/装饰 |
| Regular | `Asterura` | 40 | 30 | 0.36 | 520 / 460 | 默认 |
| Medium | `Asterura Medium` | 52 | 30 | 0.36 | 520 / 460 | 中等 |
| Bold | `Asterura` | 64 | 30 | 0.36 | 520 / 460 | 粗体 |
| Black | `Asterura Black` | 84 | 30 | 0.36 | 520 / 460 | 最重 |
| Display | `Asterura Display` | 40 | 30 | 0.36 | 520 / 460 | 标题、海报、24px 以上 |
| Text | `Asterura Text` | 48 | 40 | 0.42 | 500 / 480 | 正文、14–24px |
| Micro | `Asterura Micro` | 56 | 44 | 0.46 | 500 / 480 | 小字、10–14px |

## 6. 端点/拐角

当前生产 TTF 固定使用 **Round / Round**（圆端 + 圆角）。`build_font.py` 保留了 `round / flat-miter / flat-bevel` 实验开关，但 `Variant.stroke_style` 和发布构建都固定为 `round`；历史风格对比页不随仓库或发布包分发。

## 7. 构建可复现性

`tools/build_font.py` 在保存前把 `head.created` 和 `head.modified` 固定为 `tools/asterura_common.py` 的 `BUILD_EPOCH`（Unix 秒，写入时转换为 TrueType 的 1904 纪元）；可通过环境变量 `SOURCE_DATE_EPOCH` 覆盖。TTC 和 WOFF2 加载字体时设置 `recalcTimestamp=False`，避免 fontTools 重新写入当前时间。相同源数据和工具版本会生成字节一致的 TTF/TTC/WOFF2。

## 8. 已知设计限制

- 模板只有水平、+60°、−60° 三种方向，没有竖笔和曲线；`T`、`K`、`1` 只能近似。
- 大小写靠线段组合区分，不靠尺寸；`C/c`、`O/o`、`X/x`、`S/s` 区分度天然较弱。
- 不含重音字符和 CJK。
- 标点固定推进，不参与凸包字距。
