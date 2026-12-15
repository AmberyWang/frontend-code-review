# Vue Router

适用于路由、参数和导航守卫。按实际版本和可达路径复核。

[R](https://github.com/vuejs-ai/skills/blob/198f0cd8f7f9c0a3d9b566ccc16de6677519ee78/skills/vue-router-best-practices/SKILL.md) · [RD](https://router.vuejs.org/guide/advanced/navigation-guards.html)。来源列标出参考主题，“实践”表示本项目归纳。编号和等级由本项目定义。

| 编号 | 等级 | 检查与影响 | 排除条件与回归验证 | 来源主题 |
| --- | --- | --- | --- | --- |
| FE-ROUTE-001 | 强制 P1 | 当同一路由参数变化且组件复用，若只依赖初次挂载或 [beforeEnter](https://router.vuejs.org/guide/advanced/navigation-guards.html#per-route-guard)，可能继续展示旧详情。 | 核查组件更新守卫、参数侦听、按键重新挂载或数据加载器。由详情 A 切到 B 再返回，核对内容与地址。 | R守卫 |
| FE-ROUTE-002 | 强制 P1 | beforeRouteEnter 访问尚未创建的组件实例 | 冷进入目标路由，核查回调时机 | R守卫 |
| FE-ROUTE-003 | 强制 P1 | 异步校验未返回也未等待就完成导航 | 延后校验并返回失败，核对最终位置 | R守卫 |
| FE-ROUTE-004 | 强制 P1 | 重定向目的地再次满足同一守卫 | 从目标页直接进入，检查终止条件 | R守卫 |
| FE-ROUTE-005 | 强制 P1 | 使用 next 时同一分支重复调用或遗漏调用 | 遍历允许、取消、跳转分支，返回值模式除外 | R守卫 |
| FE-ROUTE-006 | 推荐 P2 | 仅检查 Promise 成功便认定导航已完成 | 模拟取消或重复导航，核对返回的导航失败对象 | RD导航 |
| FE-ROUTE-007 | 推荐 P2 | 同时提供 path 和 params 却依赖参数替换 | 比较 resolve 结果和目标路径 | RD命名路由 |
| FE-ROUTE-008 | 推荐 P2 | 写入查询参数时丢失其他独立筛选条件 | 已有筛选后修改排序，确认契约是否要求保留 | RD查询 |
