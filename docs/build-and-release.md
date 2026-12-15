<!-- 事实源：docs/build-and-release.md。维护者文档，不进入发布包的 docs/。 -->

# Asterura 构建与发布

本文件是维护者的事实源：公开仓库边界、构建顺序、预览图矩阵、版本提升和发布检查。

## 1. 环境

- Windows 10/11 + Git Bash（项目当前开发环境），或 Linux/macOS。
- Python 3.12+。
- 构建依赖：

```bash
python -I -X utf8 -m pip install -r tools/requirements.txt
```

- 可选：`uharfbuzz`、`opentype-sanitizer` 用于额外验证。
- 预览图需要 Chromium 内核浏览器：Microsoft Edge 或 Google Chrome。`tools/shoot_pages.py` 会依次查找 `BROWSER` 环境变量、`msedge`、`chrome`、`chromium` 和常见安装路径。

## 2. 一键构建

本地发布（重渲染 `docs/images/` 预览图）：

```bash
python -I -X utf8 tools/build_release.py --screenshots
```

CI / 无浏览器环境（沿用已提交的 `docs/images/*.png`）：

```bash
python -I -X utf8 tools/build_release.py
```

内部顺序：

1. `build_variants.build_all()`：构建 5 字重 + 3 光学尺寸，写入 `tools/out/variants/`。
2. `clean_package()` / `copy_variants()`：清空并安装 TTF 到被忽略的 `asterura-final/`。
3. `build_ttc()`：生成 8 面 `Asterura.ttc`。
4. `preview_pages()`：同步 `editor.html` 数据，生成 `asterura-final/` 下的预览页（specimen、weight-compare、optical-compare）。
5. `build_docs.build_package()`：从 `docs/release-readme.md` 渲染包内 README；复制 `data-format.md`、`font-spec.md`、`CHANGELOG.md`。
6. `shoot_pages`（仅 `--screenshots`）：把 3 张预览图重渲染到 `docs/images/`。
7. `build_web.main()`：生成 WOFF2、Web CSS/demo、`dist/Asterura-<版本>/`、`SHA256SUMS` 和 zip。
8. `check_release.main()`：字体、TTC、文档、链接、预览图和 dist 校验。

`asterura-final/` 和 `dist/` 都是生成目录，不进入 git。

## 3. 公开边界

**公开仓库只保留源与规范：**

- `hex-font.csv`、`punct.csv`
- `editor.html`、`符号编辑器.html`
- `segments.svg`
- `tools/` 里的构建与检查脚本、`tools/README.md`、`tools/requirements.txt`
- `docs/data-format.md`、`docs/font-spec.md`、`docs/build-and-release.md`、`docs/release-readme.md`
- `docs/images/` 里的 3 张策展预览图（手工重渲染后提交）
- `README.md`、`README.en.md`、`CHANGELOG.md`、`CONTRIBUTING.md`
- `LICENSE`、`OFL.txt`
- `.github/workflows/build.yml`、`.gitignore`、`.gitattributes`

**不提交/不公开：**

- `asterura-final/**`、`dist/**`、`tools/out/**`、`__pycache__/`、`*.ots.ttf`
- 由 `build_docs` 生成的包内 README / 文档副本
- 内部验收页（compat-test、font-demo、font-test、text-demo）、符号校样、风格对比页及对应模板/脚本
- 设计实验、失败方案、备份、分叉 CSV、外部参考图

这些内部过程文件保存在仓库外的私有目录中，不参与构建，也不进入发布包。

## 4. 预览图矩阵

`tools/shoot_pages.py` 从 `asterura-final/` 的预览页渲染到 `docs/images/`：

| 输出 | 源页面 | 视口 | 缩放 |
|---|---|---|---:|
| `docs/images/specimen.png` | `specimen.html` | 1600×2050 | 1 |
| `docs/images/weight-compare.png` | `weight-compare.html` | 1280×1300 | 1 |
| `docs/images/optical-compare.png` | `optical-compare.html` | 1280×1500 | 2 |

运行：

```bash
python -I -X utf8 tools/shoot_pages.py
python -I -X utf8 tools/shoot_pages.py --check
```

`--check` 只验证 `docs/images/` 下 PNG 存在且尺寸正确。发布前用 `build_release.py --screenshots` 重渲染。

样张默认配色是 `editorial`（暖纸 + 锈红）。对比其他配色：

```bash
python -I -X utf8 tools/make_specimen.py --palette cobalt --out tools/out/specimen-cobalt.html
```

可用配色：`editorial`、`cobalt`、`vermillion`、`forest`、`midnight`。发布构建始终使用 `editorial`。

## 5. 版本提升

事实源是 `tools/asterura_common.py` 的 `VERSION` 和 `RELEASE_VERSION`：

1. 修改 `VERSION`（字体内部版本，如 `1.001`）和 `RELEASE_VERSION`（如 `v1.0.1`）。
2. 在 `CHANGELOG.md` 增加对应版本条目。
3. 运行 `python -I -X utf8 tools/build_release.py --screenshots`。
4. CI 从 `asterura_common.py` 读取版本，不硬编码 artifact 名。
5. 检查 `dist/Asterura-<版本>.zip` 和 `dist/Asterura-<版本>/SHA256SUMS`。

### 自动发布

- 推 `main` 或 PR：只运行构建、检查和上传 Actions artifact，不会创建 Release。
- 推 `v*` tag：校验 tag 与 `RELEASE_VERSION` 一致，构建检查后自动创建/更新 GitHub Release。
- Release 附件：`Asterura-<版本>.zip`、`Asterura.ttc` 和 8 个单独 TTF。
- Release 说明从 `CHANGELOG.md` 对应版本段落生成；没有该段落时回退为 GitHub 自动 notes。
- 使用内置 `GITHUB_TOKEN`；release job 申请 `contents: write`。如果仓库的 Actions 默认权限是只读，需要到 Settings → Actions → General 改为 Read and write。

## 6. dist 发布包

发布包只包含交付物：

```text
Asterura-<版本>/
├── Asterura.ttc
├── fonts/                 5 个字重
├── fonts/optical/         3 个光学尺寸
├── web/                   WOFF2 + CSS + demo + 许可证
├── docs/                  README、数据格式、字体规格、CHANGELOG
├── OFL.txt
├── LICENSE
└── SHA256SUMS
```

发布包**不包含** `source/`、预览 PNG、测试页或内部文档。源码与构建脚本在 GitHub 仓库。

`build_web.py` 会删除 `dist/` 下旧的 `Asterura-v*` 目录和 zip，避免旧版本混入当前发布。

## 7. 发布检查清单

- [ ] `python -I -X utf8 tools/build_release.py --screenshots` 成功，`check_release.py` 输出 OK。
- [ ] `python -I -X utf8 tools/shoot_pages.py --check` 通过。
- [ ] `git status` 只包含预期的源文件、文档和 `docs/images/` 更新（不出现 `asterura-final/` 或 `dist/`）。
- [ ] 包内 `README.md` 有 `GENERATED` 标记，版本号正确。
- [ ] `dist/Asterura-<版本>/docs/README.md` 描述的是 dist 布局。
- [ ] 推 `v<版本>` tag 后，Actions 的 `release` job 成功，Release 页有 zip、`Asterura.ttc` 和 8 个 TTF。
- [ ] dist 内没有 `source/` 和 `*.png`。
- [ ] `docs/images/` 只有 3 张策展预览图。
- [ ] 仓库中不存在把 Flat/Miter 写成当前生产版的文案。
- [ ] 没有 `字体说明.txt`、`标点编辑器.html`、旧 `编辑器.html`、测试页和符号校样。

## 8. 文档维护规则

- 只编辑 `docs/` 下的源文件。
- 包内 `README.md`、`data-format.md`、`font-spec.md`、`CHANGELOG.md` 和 `dist/docs/` 下的副本都是生成物，禁止手改。
- 版本号只改 `tools/asterura_common.py`；README 中的版本由模板占位符渲染。
- `docs/images/` 的 PNG 由 `tools/shoot_pages.py` 生成，是仓库里唯一提交的图片资产。
- 实验、失败方案和内部测试页不进入本仓库，放仓库外的私有目录。
