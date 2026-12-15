# Frontend Code Review

**审查前端变更，说明什么操作会出错、影响谁、怎样复现和修复。** v1.0 收录 240 条审查规则，按 16 个主题加载。另有 255 项阿里 F2E 原文定位索引。两者有重合，分开计数。

[技能入口](SKILL.md) · [单文件版](portable/frontend-code-review.md) · [示例报告](examples/review.md) · [正反例](examples/pairs.md) · [阿里 F2E 索引](references/f2e.md) · [团队配置](config/review.toml)

## 开始审查

支持 [Agent Skills](https://agentskills.io/specification) 的客户端可以安装整个目录。使用 Skills CLI 时运行以下命令。

```sh
npx skills add AmberyWang/frontend-code-review --skill frontend-code-review
```

能读文件的 Agent 可直接打开 SKILL.md，按需读取对应分组。只支持对话的模型可附上[独立 Markdown](portable/frontend-code-review.md) 和脱敏补丁，无需联网、子代理或命令行。

> 用 frontend-code-review 审查 HEAD^ 到 HEAD。只报本次引入或激活的问题，核对调用方、失败路径和已有保护。按影响排序，附最小修复和回归步骤。不要修改文件。

> 对照阿里 F2E 审查所附 JS 和 CSS。用项目已有的格式化约定，标明规范原等级，把无法验证的条款单列。

**输出示例**　P1 · FE-ASYNC-001 · 静态确认。输入 A 后再输入 B，B 先完成，随后 A 的失败分支清空了 B 的结果。成功分支已有序号保护。建议让错误分支也核对序号，按相反顺序完成两次请求验证。

## 规则目录

| 主题 | 条数 | 何时读取 |
| --- | ---: | --- |
| [JavaScript](rules/core.md) | 35 | 变量、控制流、函数、集合和模块 |
| [TypeScript](rules/typescript.md) | 20 | TS、TSX 或 Vue 的 TS 脚本 |
| [HTML](rules/html.md) | 15 | HTML 页面和模板语义 |
| [CSS 与预处理器](rules/css.md) | 20 | 样式表与组件样式 |
| [Vue 3](rules/vue.md) | 30 | Vue 3 组件、组合函数和响应式逻辑 |
| [Pinia](rules/pinia.md) | 10 | Store 与状态同步 |
| [Vue Router](rules/router.md) | 8 | 路由、参数和导航守卫 |
| [React](rules/react.md) | 25 | React、JSX、Hooks 和组件组合 |
| [HTTP 与异步](rules/async.md) | 12 | 接口、并发、提交或重试 |
| [WebSocket](rules/socket.md) | 8 | 连接、确认与重连 |
| [界面与表单](rules/interaction.md) | 15 | 表单、弹窗、键盘和可访问性 |
| [性能](rules/performance.md) | 12 | 加载、渲染、缓存和包体 |
| [移动端 H5](rules/mobile.md) | 8 | 触屏、移动端布局和分页 |
| [消息与语音](rules/media.md) | 8 | 消息、录音、流式内容和转写 |
| [埋点](rules/tracking.md) | 6 | 统计、曝光和时长 |
| [工程与测试](rules/engineering.md) | 8 | 依赖、构建、测试和公开契约 |

## 四个主要参考来源

| 来源 | 采用方式 | 边界 |
| --- | --- | --- |
| [阿里 F2E](https://github.com/alibaba/f2e-spec/blob/beb1ac899ea6dab206331263bbcdcad8f8fe336e/docs/coding/javascript.md) | JS 112 项、TS 27 项、HTML 17 项、CSS 31 项、React 68 项均可按原文行号检索 | 索引覆盖固定版本五份文档中以明确等级标注的列表项。条款不是全部默认启用 |
| [Dify 的审查流程](https://skills.sh/langgenius/dify/frontend-code-review) | 确认基线、追踪被移除行为、排查受影响消费者和公开契约、排除存量问题 | 参考 Skills.sh 的 Evidence First 摘要，未套用 Dify 的项目约定 |
| [Vue 社区](https://github.com/vuejs-ai/skills/blob/198f0cd8f7f9c0a3d9b566ccc16de6677519ee78/skills/vue-best-practices/SKILL.md) | 响应式、组件传值、组合函数、Pinia、导航和组件测试 | 按实际框架版本复核，不强制改写既有架构 |
| [Vercel React](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/react-best-practices/SKILL.md)、[组合模式](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/composition-patterns/SKILL.md)、[界面规则](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/web-design-guidelines/references/command.md) | 检查数据请求、渲染、组件状态、表单、焦点、触摸和布局 | 选取适合代码评审的主题，性能推测需要测量 |

各分组注明来源主题，检查条件、反例和优先级由本项目制定。业务规则中的“实践”可由团队结合协议调整。第三方规则按主题借鉴，不宣称完整复刻其他 Skill。

## 可选工具

在技能仓库根目录运行。Git 和 Python 3.11+ 即可生成计划。默认只比较已提交版本。PR 基线请先取共同祖先，工作区和片段由 Agent 直接审查。

```sh
python3 scripts/plan.py --repo /path/to/project --base HEAD^ --head HEAD --details
```

脚本按两端最近的包清单、导入、文件类型和差异词汇建议分组。base 和 head 分别记录旧行与新行。删除与新增分开列出。ids 列出建议条目，--details 附上去重后的规则内容。关键词无法判断真实作用域、接口约定或问题归属。

需要本地语法检查时参阅 [ESLint、Vue、React Hooks 与 Stylelint 使用说明](lint/README.md)。安装依赖是可选步骤。脚本没有覆盖的语义问题仍由 Agent 复核。

## 配置与迭代

复制 [TOML 模板](config/review.toml) 到可信位置，使用 --config 指定副本。exclude 排除路径，disabled 停用编号，severity 调整等级，rule 增加指定路径的团队规则。路径以仓库根目录为准。私有配置与评审输出留在使用方环境。

修改 rules 下的分组后，同步入口、计数与测试。重新生成单文件并运行测试。

```sh
python3 scripts/bundle.py
python3 -m unittest discover -s tests -v
python3 scripts/evaluate.py
```

最后一条导出 16 个独立题面。保持同一模型、提示和输入，分别用新旧版本审查。人工复核报告后，将每题确认的规则编号按题号写成 JSON，例如 `{"C01":["FE-JS-001"],"C02":[]}`，实际需含全部题号。用 `python3 scripts/evaluate.py --results /path/to/answers.json` 对比[预期答案](tests/cases.md)。输出命中、漏报、误报、重复数、精确率、召回率和阴性样例误报率。编号匹配无法替代对触发路径和修复正确性的人工判断。

未安装静态检查工具时，集成测试会明确跳过。自动测试只验证工具行为及规则完整性，不能证明任意模型都能发现所有缺陷。
