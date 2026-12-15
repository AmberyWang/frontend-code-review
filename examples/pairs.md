# 五组正反例

均为虚构的局部示意。每行对比同一条件下的两种实现，实际审查仍需核对上下文。

| 规则和前提 | 需要复核的写法 | 对照写法 | 如何识别误报 |
| --- | --- | --- | --- |
| FE-PINIA-001 · count 需要持续显示 | `const { count } = useCounter()` | `const { count } = storeToRefs(useCounter())` | 仅保留点击时的值或解构 action 可接受 |
| FE-JS-003 · 零是有效页码 | `const page = input.page \|\| 1` | `const page = input.page ?? 1` | 若协议从 1 起且明确忽略 0，则无需调整 |
| FE-REACT-001 · 同一实例可切换加载状态 | `if (loading) return null` 在 useState 前 | 将 useState 移到提前返回之前 | 加载状态完全由父级决定且子组件独立挂载时，核对每个组件内的调用顺序 |
| FE-ROUTE-001 · 详情组件按参数复用 | `onMounted(() => load(route.params.id))` | `watch(() => route.params.id, load, { immediate: true })` | 已按参数重建组件时无需重复加载。load 须支持对应参数，并独立处理异步乱序 |
| FE-WS-001 · 同时等待多条确认 | `pending = resolve` | `pendingById.set(id, resolve)` 并在完成、超时、关闭时清理 | 协议严格串行且控制帧不占用等待状态时，单槽可以成立 |

## FE-TRACK-001 · 可选统计服务

若在保存前直接调用未就绪的服务，点击可能只执行到第一行。

```js
metrics.track(buildEvent(draft))
return save(draft)
```

一种可行做法是把参数求值、SDK 调用和异步拒绝都放在非必要统计的错误处理范围内。下面假定保存不依赖统计结果。

```js
async function record(draft) {
  try {
    await globalThis.metrics?.track(buildEvent(draft))
  } catch {
    // 这项统计允许丢弃，业务错误仍由保存调用方处理。
  }
}

void record(draft)
return save(draft)
```

分别让 SDK 缺失、构造参数抛错和上报异步拒绝，再验证保存成功和失败仍能传递到原来的处理函数。若统计必须成功才能继续，按明确契约审查。
