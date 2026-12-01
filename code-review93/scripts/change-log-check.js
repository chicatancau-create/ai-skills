#!/usr/bin/env node
// dev-guard 台账检查器：扫工作区 变更.md，列出未闭单的节
// 用法：node change-log-check.js <变更.md 绝对路径>
// 出口：0=正常扫完（有未闭单也算正常），2=文件给错、读不了、或代码围栏没闭合（那种情况结果不可信）
'use strict';
const fs = require('fs');

const file = process.argv[2];
if (!file) {
  console.error('用法: node change-log-check.js <变更.md 绝对路径>');
  process.exit(2);
}
if (!fs.existsSync(file)) {
  console.error('找不到文件: ' + file);
  process.exit(2);
}

let raw;
try {
  raw = fs.readFileSync(file, 'utf8');
} catch (err) {
  // 给成目录、没权限、文件被占用：说清是哪个文件、什么原因，不甩一屏异常栈
  console.error('读不了文件: ' + file + '（' + err.message + '）');
  process.exit(2);
}

const lines = raw.split(/\r?\n/);
const sections = [];
let cur = null;
let inFence = false;
for (const line of lines) {
  // 代码围栏内的模板行不算真单（SKILL.md 式样例贴进台账时不误报）
  if (/^\s*```/.test(line)) { inFence = !inFence; continue; }
  if (inFence) continue;
  const h = line.match(/^##\s+(.*)/);
  if (h) {
    cur = { title: h[1].trim(), boxes: [], conclusion: '', result: '', hasScope: false, level: '' };
    sections.push(cur);
    continue;
  }
  if (!cur) continue;
  const t = line.trim();
  if (/^范围[:：]/.test(t)) cur.hasScope = true;
  const lv = t.match(/^级别[:：]\s*(L\d)/);
  if (lv) cur.level = lv[1];
  const b = t.match(/^-\s+\[( |x|X)\]\s*(.*)$/);
  if (b) cur.boxes.push({ done: b[1].toLowerCase() === 'x', text: b[2] });
  if (/^结果[:：]/.test(t)) cur.result = t;
  if (/^结论[:：]/.test(t)) cur.conclusion = t;
}

// 围栏没闭合 = 后面的内容全被当成代码跳过了。这时报「0 张未闭单」是假绿，必须拦下
if (inFence) {
  console.error('台账里有代码围栏（```）没闭合：围栏之后的内容没扫到，结果不可信。先补上闭合的 ``` 再跑');
  process.exit(2);
}

// 变更单节 = 有范围行或验收框的 ## 节；其余标题节忽略
const tickets = sections.filter(s => s.hasScope || s.boxes.length > 0);
let open = 0;
const closed = [];
const report = [];
for (const t of tickets) {
  const unchecked = t.boxes.filter(b => !b.done);
  // 状态位锚定：只认「结论：/结果：」紧跟的判定值，散文里出现同款词不误伤
  const badConclusion =
    !t.conclusion ||
    /^结论[:：]\s*(部分过|没过|待验|待回填|未回填)/.test(t.conclusion) ||
    /^结果[:：]\s*(待验|待回填|未回填)/.test(t.result);
  // 清单条数执法：验收清单纪律是 2-5 条（SKILL.md 清单门）；L1 单免清单门（一行式留痕不算违规）
  const badCount =
    t.level === 'L1'
      ? ''
      : t.boxes.length === 0
        ? '缺验收清单'
        : t.boxes.length < 2 || t.boxes.length > 5
          ? '清单 ' + t.boxes.length + ' 条不在 2-5，判级或清单要回切'
          : '';
  if (unchecked.length === 0 && !badConclusion && !badCount) {
    closed.push(t.title);
    continue;
  }
  open++;
  report.push('● 未闭: ' + t.title);
  for (const u of unchecked) report.push('    未验: ' + u.text);
  if (badConclusion) report.push('    结论异常: ' + (t.conclusion || '(缺结论行)'));
  if (badCount) report.push('    清单异常: ' + badCount);
}

console.log('台账: 变更单 ' + tickets.length + '，已闭 ' + closed.length + '，未闭 ' + open);
if (!tickets.length) console.log('（没识别到变更单。确认给的是工作区根目录的 变更.md，并且节里有「范围：」行或验收勾选框；L1 一行式留痕不算单）');
if (report.length) console.log(report.join('\n'));
process.exit(0);
