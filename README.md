# Asterura · 星阵

Asterura 是一套 **12 段六边形字体**：6 条六边形边 + 6 条从顶点指向圆心的辐条，每个字形由这 12 条线中的若干段组成。统一的几何规则贯穿全部字形。

由 Mizura 设计，2026。当前版本 **v1.0.1**。

**中文** | [English](README.en.md)

![Asterura 样张](docs/images/specimen.png)

更多预览：[字重对比](docs/images/weight-compare.png) · [光学尺寸对比](docs/images/optical-compare.png)

## 包含内容

- 5 个字重：Light 300 / Regular 400 / Medium 500 / Bold 700 / Black 900
- 3 种光学尺寸：Display / Text / Micro（各自独立的 400 字重家族）
- A–Z、a–z、0–9、空格，以及 56 个标点与符号
- 内置全局凸包字偶距，以及按后一个词首字母区分的大小写词距
- 8 合 1 `Asterura.ttc`、单独 TTF、WOFF2 + CSS 网页字体
- 不含重音字符与 CJK

## 下载与安装

从 [GitHub Releases](https://github.com/Ure-Ura/asterura-font/releases) 下载：

- `Asterura-v1.0.1.zip`：完整发布包（字体、TTC、web、文档、许可证）
- `Asterura.ttc`：8 合 1 安装包
- 8 个单独 TTF：5 个字重 + 3 个光学尺寸

双击 `Asterura.ttc` 可一次安装全部 8 个字体；Windows 会把 Light / Medium / Black 显示为 `Asterura Light` / `Asterura Medium` / `Asterura Black`，Regular 和 Bold 在 `Asterura` 下。部分软件（如 Adobe Creative Cloud / Acrobat）不能直接读取 TTC，请安装 `fonts/` 下的单独 TTF。macOS 用 Font Book 安装；Linux 可复制到 `~/.local/share/fonts` 后运行 `fc-cache -f`。

发布包的 `web/` 目录包含 WOFF2、`asterura.css` 网页字体和演示页 `index.html`。

## 文档

- [数据格式](docs/data-format.md)：12 段编号、CSV 字段、坐标与编辑流程
- [字体规格](docs/font-spec.md)：度量、OpenType 表、变体参数与已知限制
- [构建与发布](docs/build-and-release.md)：从源码构建、预览图与发布流程
- [变更记录](CHANGELOG.md)

## 从源码构建

```bash
python -I -X utf8 -m pip install -r tools/requirements.txt
python -I -X utf8 tools/build_release.py --screenshots
python -I -X utf8 tools/check_release.py
```

修改字形请编辑 CSV 源数据，不要直接改 TTF；贡献约定见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

- 字体轮廓与设计数据：**SIL Open Font License 1.1**，保留字体名 **Asterura**。见 [OFL.txt](OFL.txt)。
- 构建脚本与代码：**MIT**。见 [LICENSE](LICENSE)。

修改后的字体如需公开分发，必须遵守 OFL 的保留字体名规则并改名。
