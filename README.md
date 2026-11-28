# today-infra.cn

TODAY Infrastructure 的项目入口与官方文档站：

| 地址 | 内容 |
| --- | --- |
| `https://today-infra.cn/` | [Infra Tech 框架项目页](https://infra-tech.cn/projects/today-infrastructure/) |
| `https://today-infra.cn/docs/` | TODAY Infrastructure 当前开发版参考手册 |

文档源码维护在 [`today-infrastructure/infra-docs`](https://github.com/today-tech/today-infrastructure/tree/master/infra-docs)。历史版本与 Java API 文档发布由 [#409](https://github.com/today-tech/today-infrastructure/issues/409) 跟踪。

## 部署

- 在 **Settings → Pages** 将发布来源设为 **GitHub Actions**，保留自定义域名 `today-infra.cn`。
- [Pages 工作流](.github/workflows/pages.yml) 随 `main` 更新、每日定时或手动触发。从框架仓库的 `master` 构建 Antora 手册，将生成文件放进发布产物的 `docs/`。
- 根域名配置四条 A 记录：`185.199.108.153`、`185.199.109.153`、`185.199.110.153`、`185.199.111.153`。证书签发后在 Pages 设置中启用 **Enforce HTTPS**。
