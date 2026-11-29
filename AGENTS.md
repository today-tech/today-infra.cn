# 仓库指南

## 修改与预览

- 本仓库维护静态官网和发布脚本；参考手册源码在 `today-tech/today-infrastructure` 的 `infra-docs/`，Java API 也由该框架仓库生成。
- 在仓库根目录运行 `python3 -m http.server 8000` 预览首页，无需前端构建。Pages 打包时才把框架仓库的 `.idea/icon.svg` 复制为 `assets/project-icon.svg`；直接预览源码时缺图是预期行为。
- `docs/index.html` 是模板：保留 `<!-- snapshot -->`、`<!-- latest -->`、`<!-- releases -->`。版本列表、`docs/versions.json` 和跳转页都由 `scripts/assemble-docs.py` 生成；预览完整文档站应从组装后的目录启动 HTTP 服务。

## 构建与归档

- 本仓库没有独立测试或 lint 套件。脚本改动可先运行 `bash -n scripts/build-docs.sh` 和 `python3 scripts/assemble-docs.py --help`；这两条命令不验证实际产物。
- 按 `.github/workflows/pages.yml` 复现完整构建（Ubuntu、JDK 25）：先运行 `bash scripts/build-docs.sh <框架仓库路径> <尚不存在的输出路径> snapshot`，框架检出须为 `-SNAPSHOT` 版本（CI 使用 `master`）。再按工作流在临时站点目录组装；`--site` 指向已存在且尚无 `docs/` 子目录的目录，不能指向源码根目录。
- 排查 Javadoc 构建时，使用 `build-docs.sh` 的调用方式；它通过 `scripts/archive-javadoc.gradle` 适配历史标签，无需修改标签的源码。
- 改动文档路由时，保留 `/docs/snapshot/reference/`、`/docs/snapshot/api/` 和旧版无版本号页面的跳转；旧书签依赖跳转保留查询参数和章节锚点。
- 新增归档按 `README.md` 的「归档一个版本」操作：归档工作流接收不带 `v` 的版本号，从 `v<version>` 标签构建。ZIP 先上传到 `docs-archives` Release，再登记 `docs/releases.json`；已登记的 ZIP 不覆盖，组装时会核对 SHA-256、版本和提交。`latest: null` 时不生成 `/docs/latest/`。


## 提交信息（参考 https://gitmoji.dev）

- 使用 Gitmoji **短代码**开头，格式为 `:bug: 修复……`；依据提交的主要意图选择类型，而非根据是否含测试文件、是否来自上游来选。常见类型速查：
    - 行为：`:bug:` 缺陷修复；`:ambulance:` 紧急热修；`:sparkles:` 新功能；`:zap:` 性能；`:recycle:` 重构；`:boom:` 不兼容变更；`:t-rex:` 向后兼容；`:adhesive_bandage:` 小范围非关键修复。
    - 质量：`:white_check_mark:` 仅新增/修改通过的测试；`:test_tube:` 增加预期失败的测试；`:rotating_light:` 修复编译或 lint 警告；`:lock:` 安全/隐私修复；`:goal_net:` 错误捕获；`:safety_vest:` 校验；
      `:thread:` 并发。
    - 内容：`:memo:` 文档；`:art:` 代码结构/格式；`:pencil2:` 拼写；`:speech_balloon:` 文案/字面量；`:bulb:` 源码注释；`:globe_with_meridians:` 国际化；`:label:` 类型；`:loud_sound:` 添加日志；`:mute:` 删除日志。
    - 工程：`:wrench:` 配置；`:hammer:` 开发脚本；`:construction_worker:` CI 配置；`:green_heart:` 修复 CI；`:heavy_plus_sign:` 添加依赖；`:heavy_minus_sign:` 删除依赖；`:arrow_up:` 升级依赖；`:arrow_down:`
      降级依赖；`:pushpin:` 固定依赖版本；`:bricks:` 基础设施；`:technologist:` 开发体验。
    - 维护：`:fire:` 删除代码/文件；`:coffin:` 删除死代码；`:wastebasket:` 标记弃用；`:truck:` 移动/重命名；`:package:` 构建产物/包；`:page_facing_up:` 许可证；`:see_no_evil:` `.gitignore`；`:rewind:` 回滚；
      `:twisted_rightwards_arrows:` 合并。
    - 特定领域按实际变更选择：`:alien:` 外部 API 变更适配；`:building_construction:` 架构；`:necktie:` 业务逻辑；`:card_file_box:` 数据库；`:passport_control:` 授权；`:wheelchair:` 无障碍；
      `:children_crossing:` 易用性；`:iphone:` 响应式设计；`:airplane:` 离线；`:triangular_flag_on_post:` 特性开关；`:stethoscope:` 健康检查；`:chart_with_upwards_trend:` 分析/跟踪；`:mag:` SEO；`:seedling:`
      种子数据。
    - 其他场景：`:rocket:` 部署；`:bookmark:` 版本标签；`:tada:` 项目初始化；`:construction:` 进行中；`:lipstick:` UI 样式；`:bento:` 素材；`:camera_flash:` 快照；`:clown_face:` mock；`:egg:` 彩蛋；`:alembic:`
      实验；`:monocle_face:` 数据探索；`:busts_in_silhouette:` 贡献者；`:money_with_wings:` 赞助设施；`:dizzy:` 动画；`:beers:` / `:poop:` 属于非正式语义，不用于正常移植提交。
- 中文主题用一个动宾短句说清 **实际行为变化**，避免“同步上游”“迁移测试”之类过程描述。正文只在需要说明触发条件、修复机制、兼容取舍或上游溯源时补充，避免重复主题；不要写“逐项迁移上游
  BeanWrapperAutoGrowingTests 的……；infra-beans 对应测试全类通过”一类测试报告。
- 若上游原测试或文档与代码一同提交，以生产行为为主题；仅测试或仅文档的独立提交才分别用 `:white_check_mark:` 或 `:memo:`。测试映射、运行命令及结果集中写入批末归档，不塞进每个提交正文。代码、原测试及适用中文文档优先放在同一个目标提交，不人为拆分凑数。
- 提交信息可以按照上游的来，但是要保证中文

