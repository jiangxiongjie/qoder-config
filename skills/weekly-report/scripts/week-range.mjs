#!/usr/bin/env node
// 用法: node week-range.mjs [YYYY-MM-DD]
// 输出本周(周一~周五)与下周(周一~周五)的日期和毫秒时间戳(本地时区)。
// 周六/周日调用时, "本周"自动取刚结束的工作周。
const input = process.argv[2];
const base = input ? new Date(`${input}T00:00:00`) : new Date();
if (Number.isNaN(base.getTime())) {
  console.log(`失败: 无法解析日期 "${input}", 请使用 YYYY-MM-DD`);
  process.exit(1);
}
const monday = new Date(base);
monday.setDate(base.getDate() - ((base.getDay() + 6) % 7));
monday.setHours(0, 0, 0, 0);
const add = (d, n) => { const x = new Date(d); x.setDate(d.getDate() + n); return x; };
const fmt = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const friday = add(monday, 4);
console.log(JSON.stringify({
  thisWeek: { start: fmt(monday), end: fmt(friday), startMs: monday.getTime(), endMs: add(friday, 1).getTime() - 1 },
  nextWeek: { start: fmt(add(monday, 7)), end: fmt(add(monday, 11)) },
}, null, 2));