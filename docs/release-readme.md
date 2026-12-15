<!-- 模板：docs/release-readme.md。由 tools/build_docs.py 渲染；不要直接编辑生成后的 README。 -->

# Asterura · 星阵

Asterura 是一套 **12 段六边形字体**：6 条六边形边 + 6 条从顶点指向圆心的辐条。每个字形都是这 12 条线中的若干段。

由 Mizura 设计，2026。当前版本：**{{RELEASE_VERSION}}**（字体内部版本 {{VERSION}}）。

## 文件

{{LAYOUT}}

## 安装

想一次装完，安装 `Asterura.ttc`；Windows 会把 5 个字重和 3 个光学尺寸一起安装。TTC 只是容器，不是可变字重。部分软件（包括 Adobe Creative Cloud / Acrobat）不能直接读取 TTC，请安装 `fonts/` 下的单独 TTF。

只保留 5 个主字重时，安装 `fonts/` 里的 5 个 TTF 即可；`fonts/optical/` 里的 3 个是光学尺寸，按用途选装，不是额外字重。

Windows 会把 Light / Medium / Black 显示为 `Asterura Light` / `Asterura Medium` / `Asterura Black`，Regular 和 Bold 在 `Asterura` 下，这是预期行为。macOS 双击 TTF 用 Font Book 安装；Linux 可复制到 `~/.local/share/fonts` 后运行 `fc-cache -f`。

## 网页使用

把 `web/` 目录放到站点里，保持 `asterura.css` 与 `fonts/` 的相对位置：

```html
<link rel="stylesheet" href="web/asterura.css">
<h1 class="asterura-display">Asterura</h1>
<p class="asterura-text">The quick brown fox jumps over the lazy dog.</p>
```

`.asterura-display`、`.asterura-text`、`.asterura-micro` 已经包含 `font-kerning: normal`；也可以直接打开 `web/index.html` 看效果。

## 数据与规格

- [数据格式](data-format.md)：12 段编号、CSV 字段、坐标与编辑流程。
- [字体规格](font-spec.md)：度量、OpenType 表、字重/光学尺寸、生产风格与已知边界。
- 变更记录：同目录的 `CHANGELOG.md`。

## 构建

{{SOURCE_NOTE}}

如需从源码重新构建，在仓库根目录运行：

```bash
python -I -X utf8 tools/build_release.py --screenshots
python -I -X utf8 tools/check_release.py
```

`build_release.py` 生成字体、TTC、网页资源、文档和 `dist/` 发布包；`--screenshots` 用无头浏览器重渲染 `docs/images/` 里的预览图；`check_release.py` 做结构与文档校验。修改字形请改 CSV 源数据，不要直接改 TTF；详见仓库的 `CONTRIBUTING.md`。

## 设计限制

- 只有水平、+60°、−60° 三种方向，没有竖笔和曲线。`T`、`K`、`1` 这类依赖竖笔的字只能近似。
- 大小写靠线段组合区分，不靠尺寸。`C/c`、`O/o`、`X/x`、`S/s` 这类字母区分度天然较弱。
- 标点使用固定字宽，并与相邻字母留出间距。
- 词间距按后一个词的首字母调整：大写开头 0.52 em，小写开头 0.46 em。

## 许可证

- 字体轮廓与设计数据：**SIL Open Font License 1.1**，保留字体名 **Asterura**。完整文本见发布包根目录的 `OFL.txt`。
- 构建脚本与代码：**MIT**。完整文本见发布包根目录的 `LICENSE`。
- 修改后的字体如需公开分发，必须遵守 OFL 的保留字体名规则并改名。
