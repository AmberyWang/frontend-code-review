# 移动端 H5

适用于触屏、移动端布局和分页。按实际版本和可达路径复核。

[W](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/web-design-guidelines/references/command.md) · [VA](https://github.com/youzan/vant/blob/main/packages/vant/src/list/README.zh-CN.md)。来源列标出参考主题，“实践”表示本项目归纳。编号和等级由本项目定义。

| 编号 | 等级 | 检查与影响 | 排除条件与回归验证 | 来源主题 |
| --- | --- | --- | --- | --- |
| FE-H5-001 | 强制 P2 | [分页列表](https://github.com/youzan/vant/blob/main/packages/vant/src/list/README.zh-CN.md)失败、空页、末页及重试时，检查加载、错误、游标与终止状态是否一致。 | 排除组件或请求层代管。让第二页首次失败、重试成功、随后到达末页，确认无漏页且停止请求。 | VA列表 |
| FE-H5-002 | 推荐 P2 | 固定操作条与底部系统手势区重叠 | 切换横竖屏实测，排除宿主已补偿 | W安全区 |
| FE-H5-003 | 推荐 P2 | 同一操作同时响应触摸和合成点击 | 一次轻触检查回调次数，核实事件去重 | W触摸 |
| FE-H5-004 | 推荐 P2 | 触摸被系统中断后拖动状态仍保持 | 模拟 touchcancel 后重新滑动 | W触摸 |
| FE-H5-005 | 推荐 P2 | 软键盘弹出后无法滚动到提交区 | 分别在默认和放大字体下聚焦末尾输入 | W布局 |
| FE-H5-006 | 推荐 P2 | 宿主返回与浏览器返回重复消费历史 | 打开嵌套页后单次返回，核对目标路由 | 实践 |
| FE-H5-007 | 推荐 P2 | 弹层关闭或离页后背景滚动锁未恢复 | 嵌套两层逐个关闭，确认最后一层释放 | 实践 |
| FE-H5-008 | 推荐 P2 | 刷新与翻页返回交错把旧页拼入新集合 | 先触发追加再刷新，最后完成旧的追加 | VA列表 |
