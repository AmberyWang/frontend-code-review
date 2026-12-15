# 性能

适用于加载、渲染、缓存和包体。按实际版本和可达路径复核。没有测量结果时仅列为待验证。

[RB](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/react-best-practices/SKILL.md) · [CW](https://web.dev/articles/vitals)。来源列标出参考主题，“实践”表示本项目归纳。编号和等级由本项目定义。

| 编号 | 等级 | 检查与影响 | 排除条件与回归验证 | 来源主题 |
| --- | --- | --- | --- | --- |
| FE-PERF-001 | 推荐 P2 | 无依赖请求被串行等待 | 核对依赖图和限流要求，比较瀑布图 | RBasync-parallel |
| FE-PERF-002 | 推荐 P2 | 提前等待只在少数分支需要的数据 | 测量直接返回分支，排除必要前置检查 | RBasync-defer-await |
| FE-PERF-003 | 推荐 P2 | 罕用编辑器进入首屏依赖 | 检查构建清单与首屏传输量，核实交互延迟 | RBbundle-dynamic-imports |
| FE-PERF-004 | 推荐 P2 | 聚合入口引入大量未用模块 | 对比生产打包结果，已消除则放行 | RBbundle-barrel-imports |
| FE-PERF-005 | 推荐 P2 | 非必要脚本阻塞首屏 | 禁用后对比关键资源启动，核对必须先执行的依赖 | RBbundle-defer-third-party |
| FE-PERF-006 | 推荐 P2 | 多组件同时请求同一份可复用数据 | 检查网络记录和缓存语义，排除独立刷新 | RBclient-swr-dedup |
| FE-PERF-007 | 推荐 P2 | 循环交错布局读取与样式写入 | 记录强制布局次数，只有代码猜测时待验证 | RBjs-batch-dom-css |
| FE-PERF-008 | 推荐 P2 | 渲染每行线性查找完整集合导致二次增长 | 按实际数据规模测量，核对内存代价 | RBjs-index-maps |
| FE-PERF-009 | 推荐 P2 | 首屏主图被延迟到滚动或脚本执行后加载 | 确认实际最大内容元素与请求起点 | CWLCP |
| FE-PERF-010 | 推荐 P2 | 异步内容未留空间导致已有按钮移动 | 观察布局偏移来源，区分用户主动触发的移动 | CWCLS |
| FE-PERF-011 | 推荐 P2 | 输入处理同步长任务拖延下一帧 | 记录交互轨迹，区分网络等待和主线程计算 | CWINP |
| FE-PERF-012 | 推荐 P2 | 传递整个对象集合却只消费少数字段 | 比较序列化体积，核对其他消费者 | RBserver-serialization |
