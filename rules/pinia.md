# Pinia

适用于Store 与状态同步。按实际版本和可达路径复核。

[P](https://github.com/vuejs-ai/skills/blob/198f0cd8f7f9c0a3d9b566ccc16de6677519ee78/skills/vue-pinia-best-practices/SKILL.md) · [PD](https://pinia.vuejs.org/core-concepts/)。来源列标出参考主题，“实践”表示本项目归纳。编号和等级由本项目定义。

| 编号 | 等级 | 检查与影响 | 排除条件与回归验证 | 来源主题 |
| --- | --- | --- | --- | --- |
| FE-PINIA-001 | 强制 P2 | [Pinia](https://pinia.vuejs.org/core-concepts/#destructuring-from-a-store) 的 state 或 getter 直接解构后，检查替换状态时使用方是否仍持有旧值。 | 解构 action、storeToRefs、刻意快照均可接受。替换整个字段后观察界面。与 FE-VUE-001 同根时只报本项。 | P响应式 |
| FE-PINIA-002 | 强制 P1 | 模块加载时提前调用 Store 导致尚无活动 Pinia | 冷启动并改变导入顺序，显式传入实例除外 | P初始化 |
| FE-PINIA-003 | 推荐 P2 | Setup Store 漏返回需序列化的状态 | 比较服务端与激活后快照，局部临时变量除外 | P初始化 |
| FE-PINIA-004 | 推荐 P2 | 模板监听意外把原生事件传给有可选参数的 action | 点击并检查实参，显式无参调用除外 | P响应式 |
| FE-PINIA-005 | 推荐 P2 | 筛选状态承诺可分享却只保留在内存 | 复制链接在新页打开，未要求持久化时放行 | P状态 |
| FE-PINIA-006 | 强制 P1 | 跨工作区切换后旧数据未重置 | 切换两组身份核对详情与缓存归属 | PD状态 |
| FE-PINIA-007 | 推荐 P2 | Setup Store 调用了未实现的重置动作 | 触发重置并比较初始值，区分 Options Store | PD状态 |
| FE-PINIA-008 | 推荐 P2 | action 包装层未返回底层 Promise | 调用方 await 后检查实际落库时间 | PD动作 |
| FE-PINIA-009 | 推荐 P2 | 多次注册脱离组件的订阅产生重复写入 | 重挂载两次后触发单次更新，核实取消函数 | PD订阅 |
| FE-PINIA-010 | 强制 P1 | 多个请求复用同一 Pinia 实例 | 并行构造两个应用验证状态隔离，纯客户端除外 | PD服务端 |
