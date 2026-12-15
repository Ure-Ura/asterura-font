# Asterura tools

源数据与文档的唯一真源在仓库根目录：

- `../hex-font.csv`：62 个字母/数字的线段数据
- `../punct.csv`：56 个标点/符号数据（`char, parts, advance`）
- `../docs/`：数据格式、字体规格、构建与发布说明
- `../editor.html` / `../符号编辑器.html`：编辑器
- `../docs/images/`：3 张策展预览图（README 引用）

构建与发布的完整规则见 [`../docs/build-and-release.md`](../docs/build-and-release.md)。

## 一键构建

```bash
python -I -X utf8 -m pip install -r tools/requirements.txt
python -I -X utf8 tools/build_release.py --screenshots
python -I -X utf8 tools/check_release.py
```

本地发布用 `--screenshots` 重渲染 `docs/images/` 预览图并打包；CI/无浏览器环境省略该参数，沿用已提交的 PNG。

`build_release.py` 会：

1. 构建 5 档字重 + 3 档光学尺寸；
2. 清空并安装 TTF、TTC 到被忽略的 `asterura-final/`；
3. 生成本地预览页（specimen、weight/optical 对比页）；
4. 从 `docs/release-readme.md` 渲染 README，并复制数据格式/字体规格；
5. 生成 WOFF2、Web CSS/demo、`dist/` 发布包和 zip；
6. 运行结构、文档、链接、预览图尺寸和 dist 一致性检查。

`asterura-final/` 和 `dist/` 是生成目录，不进入 git。预览图是独立步骤（需要 Chromium 内核浏览器）：

```bash
python -I -X utf8 tools/shoot_pages.py
python -I -X utf8 tools/shoot_pages.py --check
```

## 模块

| 文件 | 作用 |
|---|---|
| `asterura_common.py` | 模板几何、CSV 读取、版本/路径、变体清单、base64/PNG 工具 |
| `build_font.py` | 单个 TTF 的轮廓/度量/GPOS/legacy kern 构建核心 |
| `build_variants.py` | 按变体清单构建 5 字重 + 3 光学尺寸 |
| `make_specimen.py` | 主样张（默认 `editorial` 配色） |
| `make_variant_pages.py` | 字重 / 光学尺寸对比页 |
| `build_docs.py` | 渲染发布 README，复制数据格式/字体规格/CHANGELOG |
| `sync_editor.py` | 把 DATA / PUNCT_DATA / PUNCT_ADV 同步进 `editor.html` |
| `shoot_pages.py` | 无头浏览器渲染/校验 `docs/images/` 预览图 |
| `build_release.py` | 一键发布构建 |
| `check_release.py` | 检查字体、TTC、文档、链接、预览图和 dist |
| `build_web.py` | 生成 WOFF2、Web CSS/demo、dist 目录和 release zip |

## 依赖

```bash
python -I -X utf8 -m pip install -r tools/requirements.txt
```

`uharfbuzz` 和 `opentype-sanitizer` 只用于额外验证，不是构建必需。`shoot_pages.py` 需要本机安装 Edge/Chrome/Chromium，或通过 `BROWSER` 环境变量指定路径。
