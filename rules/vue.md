# Vue 3、Pinia 与路由

按所在包实际版本判断。Vue 官方文档解释框架行为，下面的检查条件、编号与优先级属于本项目。Vue 2 或框架不明时，只报告能从代码独立证明的后果。

| 编号 | 等级 | 检查与影响 | 排除条件与回归验证 |
| --- | --- | --- | --- |
| FE-VUE-001 | 强制 P2 | [响应式对象](https://vuejs.org/guide/essentials/reactivity-fundamentals.html)的基本值脱离代理后，依赖它的显示或提交值可能停留在初始状态。 | 排除显式快照、ref 和 Vue 3.5+ 同一 script setup 中编译器处理的 [defineProps 解构](https://vuejs.org/guide/components/props.html#reactive-props-destructure)。更新父值后检查视图及提交值。 |
| FE-VUE-002 | 强制 P1 | 改动 [v-model](https://vuejs.org/guide/components/v-model.html) 或自定义事件时，对照父子两端的属性名、事件名、参数形状和触发顺序。警惕先清空后读取。 | 核对 defineModel、事件转发和显式映射。验证输入、清空、确认三次事件的值和调用次数。 |
| FE-VUE-003 | 强制 P2 | 追踪[侦听器](https://vuejs.org/guide/essentials/watchers.html#side-effect-cleanup)、计时器、全局事件与订阅的所有者。依赖变化、停用或卸载后，旧回调是否仍改写页面。 | 同步创建的组件侦听器可自动停止，但已发出的异步工作需单独核对。验证反复挂载与切换。Vue 3.5 的 onWatcherCleanup 需在 await 前注册。 |
| FE-VUE-004 | 推荐 P2 | 重排或过滤有输入状态的[列表](https://vuejs.org/guide/essentials/list.html#maintaining-state-with-key)时，重复或不稳定的 key 会让局部状态跟错对象。 | 静态无状态列表不因索引键单独报错。在第二行输入草稿后删除首行，检查草稿所属记录。 |
| FE-PINIA-001 | 强制 P2 | [Pinia](https://pinia.vuejs.org/core-concepts/#destructuring-from-a-store) 的 state 或 getter 直接解构后，检查替换状态时使用方是否仍持有旧值。 | 解构 action、storeToRefs、刻意快照均可接受。替换整个字段后观察界面。与 FE-VUE-001 同根时只报本项。 |
| FE-ROUTE-001 | 强制 P1 | 当同一路由参数变化且组件复用，若只依赖初次挂载或 [beforeEnter](https://router.vuejs.org/guide/advanced/navigation-guards.html#per-route-guard)，可能继续展示旧详情。 | 核查组件更新守卫、参数侦听、按键重新挂载或数据加载器。由详情 A 切到 B 再返回，核对内容与地址。 |
