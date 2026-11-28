# today-infra.cn

TODAY Infrastructure 的项目短域名入口。访问 `https://today-infra.cn/` 时，浏览器会跳转到 [Infra Tech 的框架项目页](https://infra-tech.cn/projects/today-infrastructure/)。框架项目页和文档由 [Infra Tech 官网仓库](https://github.com/today-tech/infra-tech.cn) 维护。

## 部署

- GitHub Pages 使用 `main` 分支的根目录，`CNAME` 指定自定义域名 `today-infra.cn`。
- `index.html` 用 HTML 页面跳转，保留可手动点击的项目链接。修改目标时同步更新跳转、规范链接和手动链接。
- 根域名配置四条 A 记录：`185.199.108.153`、`185.199.109.153`、`185.199.110.153`、`185.199.111.153`。证书签发后在 Pages 设置中启用 **Enforce HTTPS**。
