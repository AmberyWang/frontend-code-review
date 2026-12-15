# 示例评审 · 搜索结果为何会倒退

虚构片段。页面每次搜索都会调用 refresh，lookup 的每次调用均返回独立且可完成的 Promise，结果应始终对应最后一次输入。旧版按请求编号过滤响应，新版删除了比较。

```diff
 let latest = 0
 async function refresh(query) {
   const version = ++latest
   const data = await lookup(query)
-  if (version !== latest) return
   results.value = data
 }
```

## 示例输出

**建议恢复请求编号判断。发现 1 项回归。**

**P1 · FE-ASYNC-001 · 工程实践 · 静态确认 · refresh 中写入 results 的位置**

先搜 A 再搜 B。若 B 先返回，页面先展示 B，随后 A 会覆盖它。旧版的版本比较会丢弃 A。两次调用可独立完成。

恢复已删除的比较。用两个可控的 Promise 让 B 先完成，再完成 A，断言最终仍显示 B。补测旧请求失败时能否覆盖新页面状态。

范围仅为所给变更，未运行浏览器或核对请求库。若尚不能确认 lookup 允许两次响应均返回，应将结论移到待验证。

## 对照用例

若版本判断仍在、或新响应写入独立查询键且界面只读当前键，则不报该缺陷。
