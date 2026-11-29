# today-infra.cn

TODAY Infrastructure 的项目入口与官方文档站：

| 地址 | 内容 |
| --- | --- |
| `https://today-infra.cn/` | TODAY Infrastructure 项目首页 |
| `https://today-infra.cn/docs/` | 文档中心和版本选择 |
| `https://today-infra.cn/docs/snapshot/` | 当前开发版参考手册，Java API 位于 `snapshot/api/` |
| `https://today-infra.cn/docs/<version>/` | 已归档版本，参考手册和 Java API 分别位于 `reference/` 和 `api/` |

文档源码维护在 [`today-infrastructure/infra-docs`](https://github.com/today-tech/today-infrastructure/tree/master/infra-docs)。历史版本与 Java API 文档发布由 [#409](https://github.com/today-tech/today-infrastructure/issues/409) 跟踪。

## 部署

- 在 **Settings → Pages** 将发布来源设为 **GitHub Actions**，保留自定义域名 `today-infra.cn`。
- [Pages 工作流](.github/workflows/pages.yml) 随官网 `main` 更新、框架 `master` 更新或手动触发。每次从框架仓库的 `master` 构建开发版 Antora 和 Java API，并将已登记的历史归档一起发布。带章节锚点的旧版手册链接会跳转到开发版对应页面。
- 要启用框架仓库的自动触发，在 `today-infrastructure` 的 **Settings → Secrets and variables → Actions → Secrets** 添加 `DOCS_DEPLOY_TOKEN`。使用仅授权 `today-tech/today-infra.cn`、具备 **Actions: Read and write** 权限的细粒度令牌。未配置时，框架工作流会提示并跳过；仍可在官网仓库的 **Actions → Deploy project site and documentation → Run workflow** 选择 `main` 手动运行。
- 官网首页和文档中心使用仓库内的 [`assets/logo.svg`](assets/logo.svg)，可直接本地预览。Antora 手册构建时仍从框架仓库的 `.idea/icon.svg` 取图标。
- 根域名配置四条 A 记录：`185.199.108.153`、`185.199.109.153`、`185.199.110.153`、`185.199.111.153`。证书签发后在 Pages 设置中启用 **Enforce HTTPS**。
- 在 **Settings → Secrets and variables → Actions → Variables** 设置仓库变量 `ICP_RECORD`，填写完整的 ICP 备案号（含网站序号）。下次构建后，首页和文档中心的页脚会显示备案号，并链接到工信部备案查询；未设置或留空时不显示。本地组装时可给 `scripts/assemble-docs.py` 传 `--icp-record '<备案号>'`。

### 归档一个版本

1. 非 SNAPSHOT 版本（包括 Draft、Alpha、Beta、RC 和正式版）发布并通过 Maven Central 和 Gradle Plugin Portal 的同步检查后，框架的 [Release 工作流](https://github.com/today-tech/today-infrastructure/blob/master/.github/workflows/release.yml) 使用 `DOCS_DEPLOY_TOKEN` 自动触发官网的[归档工作流](.github/workflows/docs-archive.yml)。归档从 `v<version>` 标签构建并校验它与发布流水线使用的提交一致。如需手动补建，在官网 Actions 中运行归档工作流并输入不带 `v` 的版本号。
2. 从工作流下载 `<version>.zip`，加入本仓库的 `docs-archives` GitHub Release，无需将生成文件提交到 Git。
3. 将工作流提供的 `version`、`commit` 和 `sha256` 写入 [`docs/releases.json`](docs/releases.json) 的 `versions`。首次归档之后保留 ZIP 和条目原样；重新部署会检查摘要和版本身份。
4. 要将某个归档设为推荐版本，显式更新 `latest` 字段。`null` 表示尚无推荐版本，不会自动把开发版当作推荐版。

GitHub Pages 发布内容上限为 1 GB，组装时会检查总大小。若归档增长超过上限，需要先迁移历史产物的托管位置，再新增版本。
