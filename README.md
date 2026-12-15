# Asterura · 星阵

Asterura 是一套 **12 段六边形字体**：6 条六边形边 + 6 条从顶点指向圆心的辐条。每个字形都是这 12 条线中的若干段。

由 Mizura 设计，2026。当前版本 **v1.0.1**。

**中文** | [English](README.en.md)

![Asterura 样张](docs/images/specimen.png)

更多样张：[字重对比](docs/images/weight-compare.png) · [光学尺寸对比](docs/images/optical-compare.png)

## 特性与字符覆盖

- A–Z、a–z、0–9、U+0020 空格，以及 56 个常用标点/符号
- 5 个字重：Light 300 / Regular 400 / Medium 500 / Bold 700 / Black 900
- 3 种光学尺寸：Display / Text / Micro；三者各自是独立的 400 字重家族，按用途选装
- 内置字偶距（kerning），现代和传统排版软件都能正确显示
- 提供 WOFF2 + CSS 网页字体
- 不含重音字符

## 下载与安装

发布包在 [GitHub Releases](https://github.com/Ure-Ura/asterura-font/releases) 下载；发布页提供完整 zip、`Asterura.ttc` 和 8 个单独 TTF。只想试一个字重，直接下对应 TTF 即可。

```text
Asterura-v1.0.1/
  Asterura.ttc     8 合 1 安装包
  fonts/           5 个字重
  fonts/optical/   3 个光学尺寸
  web/             WOFF2 + CSS + demo
  docs/            README、数据格式、字体规格、变更记录
  OFL.txt / LICENSE
```

想一次装完，双击根目录的 `Asterura.ttc`；Windows 会把 5 个字重和 3 个光学尺寸一起安装。TTC 只是把这些字体装进一个容器，不是可变字重。TTC 不能被 Adobe Creative Cloud / Acrobat 等软件直接读取，这些软件请安装 `fonts/` 下的单独 TTF。

如果你只想保留 5 个主字重，也可以只安装 `fonts/` 里的 5 个 TTF。`fonts/asterura.ttf` 是 Regular；`fonts/optical/` 里的 3 个是光学尺寸，按用途选装，不是额外字重。

Windows 会把 Light / Medium / Black 显示为 `Asterura Light` / `Asterura Medium` / `Asterura Black`，Regular 和 Bold 在 `Asterura` 下，这是预期行为。macOS 双击 TTF 用 Font Book 安装；Linux 可复制到 `~/.local/share/fonts` 后运行 `fc-cache -f`。

## 网页使用

把整个 `web/` 目录放到站点里，保持 `asterura.css` 与 `fonts/` 的相对位置：

```html
<link rel="stylesheet" href="web/asterura.css">
<h1 class="asterura-display">Asterura</h1>
<p class="asterura-text">The quick brown fox jumps over the lazy dog.</p>
```

路径按你实际放置的位置调整。`.asterura-display`、`.asterura-text`、`.asterura-micro` 已经包含 `font-kerning: normal`；也可以直接打开 `web/index.html` 看效果。

## 构造原理与设计限制

Asterura 的字形是 12 条线段中的若干段：6 条边 + 6 条辐条。它有自己的几何限制，使用前值得知道：

- 只有水平、+60°、−60° 三种方向，没有竖笔和曲线。`T`、`K`、`1` 这类依赖竖笔的字只能近似。
- 大小写靠线段组合区分，不靠尺寸。`C/c`、`O/o`、`X/x`、`S/s` 这类字母区分度天然较弱。
- 标点使用固定字宽，并与相邻字母留出间距。
- 词间距按后一个词的首字母调整：大写开头 0.52 em，小写开头 0.46 em。

完整的数据格式、坐标算法和编辑方式见 [`docs/data-format.md`](docs/data-format.md)；字体度量、OpenType 表和变体参数见 [`docs/font-spec.md`](docs/font-spec.md)。

## 从源码构建

```bash
python -I -X utf8 -m pip install -r tools/requirements.txt
python -I -X utf8 tools/build_release.py --screenshots
python -I -X utf8 tools/check_release.py
```

`build_release.py` 会生成 8 个 TTF、WOFF2、网页资源、文档和 `dist/Asterura-v1.0.1.zip`；`--screenshots` 同时重渲染 `docs/images/` 里的预览图（需要本机 Edge/Chrome）。源码与构建脚本在本仓库，发布包不包含源码。修改字形请改 CSV 源数据，不要直接改 TTF；具体流程见 [`CONTRIBUTING.md`](CONTRIBUTING.md) 和 [`docs/build-and-release.md`](docs/build-and-release.md)。

## 许可证

- 字体轮廓与设计数据：**SIL Open Font License 1.1**，保留字体名 **Asterura**。见 [`OFL.txt`](OFL.txt)。
- 构建脚本与代码：**MIT**。见 [`LICENSE`](LICENSE)。
- 修改后的字体如需公开分发，必须遵守 OFL 的保留字体名规则并改名。

## 贡献

问题、字形建议和构建问题请开 [Issue](https://github.com/Ure-Ura/asterura-font/issues)。提交代码前请阅读 [`CONTRIBUTING.md`](CONTRIBUTING.md)；版本记录见 [`CHANGELOG.md`](CHANGELOG.md)。
