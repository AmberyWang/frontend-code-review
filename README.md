# Frontend Code Review

**让 Agent 审查 JavaScript 和 Vue 3 的代码变更，说明哪次操作会失败、为什么、如何修复和验证。** 核心版包含 24 条规则，支持 Git 差异、PR/MR、文件和代码片段。仅需文本即可使用。

[技能入口](SKILL.md) · [单文件版](portable/frontend-code-review.md) · [示例报告](examples/review.md) · [验收用例](tests/cases.md)

## 开始一次审查

支持 [Agent Skills](https://agentskills.io/specification) 的客户端可安装整个目录。使用 Skills CLI 时运行以下命令。

```sh
npx skills add AmberyWang/frontend-code-review --skill frontend-code-review
```

也可以让 Agent 直接读取 SKILL.md 和相关规则。只能使用聊天框时，附上[单文件 Markdown](portable/frontend-code-review.md) 与脱敏后的补丁或片段。示例请求如下。

> 用 frontend-code-review 审查最近一次提交，对比 HEAD^ 和 HEAD。重点看异常分支和异步乱序。只报告本次引入的回归，给出最小修复和回归步骤。不要修改代码。

> 审查下面的 Vue 组件和父组件，追踪从输入、确认到提交的过程。区分静态确认、已复现和待验证，说明还缺哪些上下文。

## 按场景选规则

| 规则组 | 条数 | 重点 |
| --- | ---: | --- |
| [基础与异步](rules/core.md) | 9 | 作用域、值转换、错误传播、乱序、提交锁、接口契约、测试入口 |
| [Vue 与状态](rules/vue.md) | 6 | 响应式、事件、资源清理、列表身份、Pinia、路由复用 |
| [通信与交互](rules/interaction.md) | 9 | 消息确认、会话切换、埋点、录音、分页、焦点和表单 |

JS 基础规则选取[阿里 F2E](https://github.com/alibaba/f2e-spec) 的部分主题。框架条目链接到对应文档。业务检查、规则编号和严重程度由本项目定义。流程参考 [Dify 审查方法](https://skills.sh/langgenius/dify/frontend-code-review)，分组参考 [Vue 社区 Skill](https://github.com/vuejs-ai/skills) 和 [Vercel 界面检查](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines)。审查时无需访问这些站点。当前版本只提供 Vue 3 专项规则，其他框架可使用适用的通用项。

## 可选的本地辅助

若希望先定位变更，在本仓库根目录使用 Git 和 Python 3.9+ 运行。只使用标准库。

```sh
python3 scripts/plan.py --repo /path/to/project --base HEAD^ --head HEAD
```

脚本直接比较两个已提交版本，忽略工作区。PR 审查请将 base 设为两分支的共同祖先。重命名按删除和新增列出。输出 JSON 包含版本、相对路径、建议规则组及关键词对应的旧行和新行。路径也可能含私有信息，请在本地使用。

**脚本只定位线索。** 它不解析作用域、执行待审代码或生成缺陷结论。即使没有关键词命中，Agent 仍需审查完整变更及调用链。未运行的测试、缺少的协议和真机条件应写入报告。

## 维护规则

项目私有规范可以单独交给 Agent，说明来源、适用目录和例外。共用规则在 rules 中维护，每条写清触发条件、反例和验证方法。增删规则后同步修改计数及测试，用以下命令重新生成单文件版并验证。

```sh
python3 scripts/bundle.py
python3 -m unittest discover -s tests -v
```

自动测试覆盖规则结构、单文件一致性和 Git 差异定位。用[行为用例](tests/cases.md)另行评估 Agent 的判断，记录漏报、误报和根因重复。
