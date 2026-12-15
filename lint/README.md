# 可选静态检查

**本工具只提供差异审查线索。** 它从指定 Git 提交读取变更文件的新版本，使用技能自己的固定依赖与规则，不调用目标项目的构建脚本或 lint 配置。检查在本机完成。使用受信任的本地 Git 仓库。需要 Git、Python 3.11+、Node.js 22.14+ 和 npm。所有命令在技能根目录运行。

维护者可预先安装工具。常规文本评审不需要此步骤。

```sh
npm ci --prefix lint --ignore-scripts --no-audit --no-fund
```

以下命令检查最近一次提交。计划和结果会包含仓库相对路径，留在本地。不要把外部提供的 JSON 当作本机生成的计划。

```sh
set -o pipefail
repo=/path/to/project
python3 scripts/plan.py --repo "$repo" --base HEAD^ --head HEAD --config config/review.toml |
  node lint/check.mjs "$repo"
```

| 输出 | 解释 |
| --- | --- |
| checked、skipped、errors | 实际调用的工具、跳过的路径及解析失败。Vue 文件可同时进入两种检查 |
| candidates | 规则名、行列、关联编号和可选等级覆盖。id 为空时按额外线索复核 |
| changed | 诊断起始行是否在新增范围内。旧行也可能因本次删除保护而出错。新增行上的报警也可能已有保护 |

- ESLint 筛查未声明变量、可选链、分支贯穿、NaN、finally，Vue 插件补查计算属性副作用和条件循环，React 插件检查 Hook 顺序及依赖。默认按浏览器环境处理，CommonJS 文件增加 Node 全局变量。项目注入的全局名需人工排除。
- TS、TSX 和 Vue 的 TS 脚本使用语法解析，不执行类型检查，不使用 JS 的 no-undef。需要类型信息时参考项目已有的 tsc 或 vue-tsc 报告。
- Stylelint 检查重复属性、未知属性、无效十六进制颜色和空块，处理 CSS、SCSS、HTML 和 Vue 样式。专有语法、CSS hacks 和回退声明需人工核实。未支持文件和删除内容人工审查。
- 工具使用独立基线，未继承业务项目的局部禁用或自动导入配置。带编号的候选应用计划中的 disabled 与 severity，团队自定义语义仍由 Agent 复核。
- 正常输出退出码为 0，即使有候选也一样。发生解析失败或工具异常时为非零，不能判定为通过。
