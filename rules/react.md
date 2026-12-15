# React

适用于React、JSX、Hooks 和组件组合。按实际版本和可达路径复核。

[AR](https://github.com/alibaba/f2e-spec/blob/beb1ac899ea6dab206331263bbcdcad8f8fe336e/docs/coding/react.md) · [RC](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/composition-patterns/SKILL.md) · [RB](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/react-best-practices/SKILL.md) · [RT](https://react.dev/reference/react)。来源列标出参考主题，“实践”表示本项目归纳。编号和等级由本项目定义。

| 编号 | 等级 | 检查与影响 | 排除条件与回归验证 | 来源主题 |
| --- | --- | --- | --- | --- |
| FE-REACT-001 | 强制 P1 | 常规 Hook 在条件或提前返回之后调用 | 同一实例切换分支，排除符合版本规则的 use | AR4 |
| FE-REACT-002 | 强制 P1 | 在普通事件回调中创建 Hook | 触发事件，区分调用 Hook 与调用其返回函数 | AR4 |
| FE-REACT-003 | 推荐 P2 | Effect 漏依赖捕获旧标识 | 切换对象后检查订阅参数，稳定引用除外 | RT依赖 |
| FE-REACT-004 | 强制 P1 | Effect 重新执行前未撤销旧订阅 | 执行建立、销毁、再建立，检查活跃监听数 | RT清理 |
| FE-REACT-005 | 强制 P1 | 渲染期间无条件触发自身状态更新 | 相同输入重复渲染，排除有限条件同步 | RT更新 |
| FE-REACT-006 | 推荐 P2 | 原地修改 state 并传回同一引用 | 验证状态与子组件可见值，排除代理草稿 | AR2.4 |
| FE-REACT-007 | 推荐 P2 | 连续更新都基于旧闭包值 | 同一批次增加两次，检查函数式更新结果 | RB函数更新 |
| FE-REACT-008 | 推荐 P2 | 组件改写传入 props 的嵌套记录 | 观察兄弟视图和取消流程，排除受托可变对象 | AR2.3 |
| FE-REACT-009 | 推荐 P2 | ref 在条件卸载后仍被异步使用 | 移除节点后完成回调，检查可空处理 | AR2.5 |
| FE-REACT-010 | 推荐 P2 | 父组件内部新建组件类型导致每次重挂载 | 在子表单输入后更新父级，核对焦点和草稿 | RB内联组件 |
| FE-REACT-011 | 推荐 P2 | 用数字短路渲染导致空列表显示零 | 输入长度为零的列表，确认是否需要显示计数 | RB条件渲染 |
| FE-REACT-012 | 推荐 P2 | 不稳定 key 使有状态的行错误复用 | 重排后检查勾选和输入归属 | RT列表 |
| FE-REACT-013 | 推荐 P2 | 输入从非受控切换为受控导致值被覆盖 | 首屏空数据后异步回填，测试已输入内容 | RT表单 |
| FE-REACT-014 | 推荐 P2 | 自定义 memo 比较遗漏影响行为的回调 | 仅替换回调后点击，核对新闭包 | RT闭包 |
| FE-REACT-015 | 推荐 P2 | 通过 Effect 复制可计算值出现短暂旧结果 | 切换筛选时逐次观察提交，排除独立草稿 | RB派生状态 |
| FE-REACT-016 | 推荐 P2 | 将用户触发的写操作放进挂载 Effect | 重新挂载检查副作用次数，有幂等保护则复核 | RB事件 |
| FE-REACT-017 | 推荐 P2 | 服务端和客户端首帧使用不同时间或随机值 | 比较首帧标记，排除明确的客户端渲染 | RB水合 |
| FE-REACT-018 | 强制 P1 | 模块级可变数据混入另一请求的输出 | 并发渲染不同输入，核对请求级隔离 | RB服务端 |
| FE-REACT-019 | 推荐 P2 | 跨服务器组件边界传递环境不支持的值 | 用实际框架序列化，排除受支持的服务器函数 | RB序列化 |
| FE-REACT-020 | 推荐 P2 | 多个布尔开关允许互斥模式同时生效 | 构造真实调用组合，排除已限制的联合类型 | RC组合 |
| FE-REACT-021 | 推荐 P2 | 兄弟组件各存一份应共享的选择结果 | 一侧更新后操作另一侧，核对统一状态来源 | RC状态 |
| FE-REACT-022 | 推荐 P2 | Provider 变更遗漏子组件依赖的方法 | 挂载最小消费树，核对默认值是否掩盖错误 | RC上下文 |
| FE-REACT-023 | 推荐 P2 | 使用 React 19 的 ref 属性语义却仍支持旧运行时 | 按声明的最低 React 版本验证 ref 转发 | RC版本 |
| FE-REACT-024 | 推荐 P2 | transition 更新控制输入造成键入延迟或回退 | 连续键入，区分同步输入值和延迟结果 | RT并发 |
| FE-REACT-025 | 推荐 P2 | 每次读取外部 Store 都生成新快照导致重复渲染 | 无数据变更时比较快照引用，核对订阅契约 | RT外部状态 |
