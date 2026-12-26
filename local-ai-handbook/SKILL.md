---
name: local-ai-handbook
description: 本机（这台 Windows）《AI本地使用手册》（G:\AIrenwu\本地AI使用手册，2026-11-16 由 E:\本地AI使用手册 迁入任务区工作区）的**默认前置知识库**。每次任务开始前先检索、任务结束前判断是否回写；任务里出现报错、超时、编码乱码、命令失败、排版异常、插件/技能问题、AI 客户端连不上、或需要本机环境既有结论与取证方法时，必须查证再动手。手册记录的是这台机器上已复现、已验证的踩坑与修复（PowerShell 5.1 编码与传参、沙箱只放行工作区致写 E 盘被拒、虚拟网卡抢默认路由致域名假超时、AI 面板 1ms 连接失败误判、Excel 行高裁字、提权 .cmd 写法、中文注册表导致插件兜底失败、技能发现机制与安装位置、逆向工具箱清单等）。
---

# 本机《AI 使用手册》：默认检索与回写

## 这是什么／为什么默认要用

`G:\AIrenwu\本地AI使用手册` 是本机的 AI 工程知识库（Obsidian 仓库）。
2026-11-16 由 `E:\本地AI使用手册` 迁入 `G:\AIrenwu` 任务区根目录（E 盘已不存在）；旧文档里出现的 E 盘路径按本行理解。
里面是**这台机器特有**的、已复现并验证过的踩坑记录：不是通用编程百科，而是「同一批坑不必再踩第二次」的硬结论。

**默认行为（用户已明确要求）**：
本 skill 是**开工前的前置动作**，不是被点名才用的工具。
拿到一个任务，先按下面的「检索」流程查手册，再动手；任务结束按「回写」流程判断是否留记录。
用户不再需要每次说「查一下手册」。

## 权威边界（必须先读）

1. 系统/开发者/用户当前要求 > 目标项目自己的 `AGENTS.md` / 当前代码 / 实际命令输出 > 手册历史结论。
2. **不因为手册里有类似经验，就跳过当前项目的复现、测试与代码审查。**
3. 手册是辅助记忆，**不是**权限、审批或安全策略的替代品。
4. 网卡名、代理端口、安装路径、版本号这类**易变项**，用前必须实测复核，历史记录可能已过时。

相关文件：

- `~/.dsh/AGENTS.md`（≡ `$DSH_HOME/AGENTS.md` = `D:\DevCache\.dsh\AGENTS.md`）：用户全局规则（第〇节即「默认先查本手册」），是手册里最关键的几条铁律摘要。2026-11-16 曾发现缺失并已重建。
- `G:\AIrenwu\本地AI使用手册\首页.md`、`使用与维护说明.md`、`AI接入规则.md`、`AGENTS.md`：手册自身的规则。
- `G:\AIrenwu\README.md`：任务区总纲（7 类文件夹大纲、脚本库索引、git 双推工作流），手册是其中第 7 类。
- 本 skill 不在 `~/.dsh/skills/` 安装目录里：由 `skill-router`（本机技能总路由）按需读取本文件；旧 `scripts/handbook_search.py` 检索脚本已删除，检索用下面的症状索引 + grep。

## 任务区联动（2026-11-16 起）

手册不再是 E 盘上的独立库，而是 `G:\AIrenwu` 任务区的第 7 类文件夹，与任务区双向联动：

- 任务区总纲：`G:\AIrenwu\README.md`（7 类文件夹大纲铁律、脚本库索引、git 双推工作流）。
- 可复用脚本：`G:\AIrenwu\脚本库\`（10 分类；提交双推用 `07_机器修复与clash清理\sync-repo.ps1 -MsgFile <提交信息文件>`）。
- 任务证据：`G:\AIrenwu\01_任务归档\YYYY-MM-DD_任务名\`（01_报告/02_证据日志/03_工具脚本/04_产物）；手册记录的证据路径多指向这里。
- 联动规则记录：`03-通用/04-工程规范与安全/规则-任务区与手册一体化联动.md`。

### 当前正文记录与索引（2026-12-20 增量）

| 主题 | 记录 |
|---|---|
| 从零一步步搭建项目最高指令 | `03-通用/02-AI协作与提示词/规则-从零一步步搭建项目最高指令与禁止成品糊弄.md` |
| 三库职责与教学包例外 | `03-通用/04-工程规范与安全/规则-三库职责与教学包例外及单一进度源.md` |
| 批量路径替换误改外部镜像恢复 | `03-通用/03-调试与验证/踩坑-批量路径替换必须限定范围并恢复外部镜像误改.md` |
| ZIP 交付路径与回读判据（2026-12-21 增） | `03-通用/04-工程规范与安全/规则-ZIP交付须标准斜杠路径并全量双工具回读.md` |
| PowerShell 执行 SQL 与 MySQL 权限引导（2026-12-21 增） | `02-后端/04-数据库与ORM/踩坑-PowerShell里直接粘贴SQL不执行须走mysql客户端.md` |
| 真实数据库测试加载 env 与隔离 test 库（2026-12-21 增） | `02-后端/08-测试与质量/踩坑-真实数据库测试必须显式加载env并强制隔离test库.md` |

## 检索（每个任务开始前）

1. 打开 `G:\AIrenwu\本地AI使用手册\首页.md`，扫 `01-前端`、`02-后端`、`03-通用`、`90-模板`、`99-收件箱` 的目录名定位候选。
2. 用**症状关键词**搜索正文（不要只读文件名就下结论）：
   `grep` 模式关键词：`超时`、`乱码`、`裁字`、`提权`、`假忙`、`编码`、`BOM`、`路由`、`网卡`、`沙箱`、`插件`、`技能`、`needs-review`。
   最常用：在 `G:\AIrenwu\本地AI使用手册\03-通用` 下按关键词 grep。
3. 读取命中的记录正文，把结论当作**候选经验**，再用当前项目事实复核。

### 当前正文记录与症状索引

`03-通用`、`01-前端` 与 `02-后端` 下已有正文的记录。新增记录后**必须**同步本表。

**调试与验证**（`03-通用/03-调试与验证/`）

| 症状 / 场景 | 记录 |
|---|---|
| Codex 里配好的 Persistent（∞）/Fast 档位一重启、一切模型、一改分组就消失；Magpie 该文件被整份重写 | `03-通用/03-调试与验证/规则-Codex持续模式用派生模型目录防Magpie重写.md`（`verified` 2026-12-14：`magpie-models.json` 是 Magpie 生成物，启动/刷新模型/增删分组/切模型都整份重写，偏好不能寄存在那里。修法＝派生目录 `CODEX_HOME/persistent-mode/models.json` + `model_catalog_json` 指过去，config 只改 2 行；每轮按源目录全量重建、只补缺不改有（Persistent 补档位+`persistent_instructions`+`persistent_turn_budget`+默认档；Fast 补 `priority` 档/`additional_speed_tiers`/`default_service_tier`）；模板从 `codex debug models --bundled` 里挑原生带 persistent 的模型（本次只有 `gpt-6.3-astra`，且它默认档仍是 `low`）；源目录空要「合法 JSON+稳定 N 秒」双判。轻模式（仅登录修）修不到桌面端回写 config 的漂移） |
| 计划任务设了重启次数，守护进程被强杀后仍不重启、任务停在 Ready、`LastTaskResult=4294967295` | `03-通用/03-调试与验证/踩坑-计划任务RestartCount对被强杀进程无效需重复触发器.md`（`verified` 2026-12-14：`RestartCount` 只管动作自己失败退出，外部 TerminateProcess 不走该逻辑。兜底＝同一任务加 `-Once -At (+1min) -RepetitionInterval 1min`（不设 `-RepetitionDuration` 即无限），重复间隔别塞 `-AtLogOn`（缺 StartBoundary），普通用户 `-AtLogOn` 必须带 `-User`；实测 10/52/56 秒被拉起） |
| CC-Haha 桌面端「AI 一直复读同一段话」像死循环，连续十几轮「本次改了什么：无」 | `03-通用/03-调试与验证/踩坑-CC-Haha后台任务通知积压回放被误判为死循环.md`（`verified`：不是死循环，是同会话 20+ 个 `run_in_background` 后台 Bash 的 `<task-notification>` 在消息队列积压，主任务收尾后集中回放 15 条，每条逼模型回一轮；判据＝会话 JSONL 的 `queue-operation` 出队集中在收尾之后 + `task-id` 大量重复（40 次/24 唯一/16 个各 2 次）。三条只读排除：`settings.json` 的 `hooks` 空＝非 Stop 钩子、`scheduled_tasks.json` 的 `tasks` 空＝非定时任务、`D:\AI-Tool-State\goal-mode\` 空＝非目标模式。队列排空即自愈，**别杀 sidecar**。修法＝多套工程一条命令串跑不拆后台、dev server 收尾前 kill、并行控量并确认队列清空） |
| Electron 后台降频验收时，只读状态已隐藏但 DOM/CSS/广播没切换；或外部 show 后仍不恢复 | `03-通用/03-调试与验证/经验-Electron前后台切换验收要走应用自身事件与单实例恢复.md`（`verified`：Win32 `ShowWindow` 不保证 Electron `hide/minimize/restore` 事件；改用应用自身 `minimizeWindow()`，同 profile 第二次启动走 `second-instance → focusMainWindow()`；主时钟降频外还要查切歌交接时钟） |
| Windows 盘符根莫名出现 `home`/`usr`/`tmp`/`var` 目录且持续增长；Java/Spring Boot 日志跑到 `X:\home\ruoyi\logs` | `03-通用/03-调试与验证/踩坑-Windows下Java写死Unix绝对路径致日志落到盘符根目录.md`（`verified`：logback `log.path=/home/ruoyi/logs` 写死 Unix 绝对路径，Windows 把 `/` 开头解析成「当前盘符根 + 剩余路径」，不报错不提示；判据＝`grep -rn 'value="/'` 扫配置；改 jar 必须改 `BOOT-INF/classes/*.xml`，只改源码不生效；删日志目录前先 `jps -l -v` 停 java 进程） |
| 内联命令里 `$_`、`$变量`、反斜杠被吞，报错词风马牛不相及 | `踩坑-Bash内联传参吞PowerShell变量与反斜杠.md` |
| Bash 内联 Python 中文正则漏匹配（应中几百只中个位数）；替换后路径混出 `\x07` 控制字符、文件能正常解码但字节坏 | `03-通用/03-调试与验证/踩坑-Bash内联Python中文正则多层转义漏匹配且反斜杠加中文被吃成BEL.md`（`verified`：bash 吃掉一层反斜杠使正则变形；`\教学完成版` 的 `\教` 静默写成 BEL `\x07`；硬规矩：含反斜杠/`$` 的替换禁止 bash 内联、落 .py 脚本，替换验收=计数对账，产物必扫控制字符，中文正则命中数用 ripgrep+Python 双工具互证） |
| 文本里的 Windows 路径"少了反斜杠"、内容莫名断行、肉眼正常但 grep 不中；文件疑似含不可见控制字符 | `踩坑-Bash内联传参吞PowerShell变量与反斜杠.md`（2026-11-15 追加节：反斜杠被压单后 Python 按八进制转义消费 `\202`/`\01`/`\02`、`\n` 当换行 → 静默写出 U+0082/U+0001/U+0002；只有 `repr()` 或按码点正则能发现；**修复用的正确字符串同样会被吃**，改文件须备份 + 匹配数断言 + 写盘后复检） |
| 写文件被拒（`[sandbox: file access denied]` / 拒绝访问），或改写带 BOM 的文件后 BOM 丢失 | `03-通用/03-调试与验证/踩坑-沙箱只放行工作区致写E盘被拒且write会抹掉源码BOM.md`（`verified`：BOM 丢失与沙箱拒写均已实测；拒写不限 E 盘，工作区外一律拒；2026-11-13 由收件箱移入正式分类） |
| 写 OpenRevo（Tauri 宿主）插件页：iframe 里显示的是宿主主界面、`fetch('相对路径')` 报 `Unexpected token '<'`；插件面板整片白底浅字「惨白」；宿主日志刷 `[ERROR] [CONFIG] ... expected value at line 1 column 1` 并停止保存配置 | `03-通用/03-调试与验证/OpenRevo插件页开发三条硬规矩.md`（`verified`：2026-11-20 实机 OpenRevo v0.9.8 复现+修复+验证；三条根因＝未知相对路径兜底回宿主根路由、插件 tab 是独立 WebView2 不继承宿主皮肤、`Set-Content -Encoding UTF8` 写出 BOM 让 Rust serde 拒绝解析。对策＝子页面 base64 内嵌走 iframe `srcdoc`、`html,body` 给实色深底、config 一律用 Python utf-8 无 BOM 读写） |
| 改别的进程窗口样式「看起来成功、其实没生效」：`SetWindowLongW(hwnd,-20,...)` 返回 0、`GetLastError()=5`、`SetLayeredWindowAttributes` 返回 False，exstyle 采多久都不变；面板/状态文件却显示「分层穿透已就位」假绿 | `03-通用/03-调试与验证/踩坑-宿主以管理员运行时外部进程改不了它的窗口样式-穿透要页面自己调宿主接口.md`（`verified`：2026-11-20 实测，目标窗口属于**提权进程**时 UIPI 一律拦截，普通权限写不进去；对策＝函数返回**读回的真实值**而不是计算值，并把动作改成让页面自己调宿主接口 `set_click_through { enable }`；另注意**判断鼠标穿透要看 `WS_EX_TRANSPARENT(0x20)`，不是 `WS_EX_LAYERED(0x80000)`**） |
| 删应用/插件目录时 `Remove-Item -Recurse` 反复报「对路径 xxx 的访问被拒绝」，管理员重试也没用 | `03-通用/03-调试与验证/踩坑-删插件目录被拒是内核驱动与被注入DLL占用-先改父目录名再登记开机删除.md`（`verified`：2026-11-20 实测三层真因＝宿主按 `service.auto_start` 反复拉起伴生 exe、目录内 `.sys` 已被 `sc create` 注册成 **Running 内核驱动服务**（`RTCoreMini64`）、`.dll` 被全局钩子注入到 `svchost.exe` 等进程。修法＝先 `Move-Item` 把父目录整体改名移出应用目录（应用立刻干净）→ `sc.exe stop/delete` 驱动服务 → 剩余锁文件 `MoveFileEx(...,MOVEFILE_DELAY_UNTIL_REBOOT=4)` + `HKCU\...\RunOnce` 兜底；提权 worker 日志必须写 `%LOCALAPPDATA%\Temp`，写项目盘有时静默不生成） |
| 回收站（或系统保护目录）里的文件删不掉：`Remove-Item` / `[IO.File]::Delete` / `robocopy /MIR` 全报 `Access is denied`，`cmd /c del` 退出码 0 但文件还在，同目录能新建却删不掉自己刚建的文件 | `03-通用/03-调试与验证/踩坑-回收站删不掉不是权限问题-安全软件静默拦截与SHEmptyRecycleBin通道.md`（`verified`：四条判据＝①能建不能删 ②`del` 假成功 ③ACL 已完全控制无 Deny ④Defender 受控文件夹访问为 0 且普通目录建删正常 ⇒ 安全软件在文件系统层**只拦删除不拦写入**（本机为火绒 `HipsDaemon`）。实际删除者是白名单内的 `explorer.exe`，故改用 `SHEmptyRecycleBin(IntPtr.Zero,$null,0x7)` 即生效，实测约 73 条/秒、30 万条目约 1 小时，须后台跑并按 `$R` 占用轮询；**`Clear-RecycleBin` 会卡在孤儿 `$I` 元数据（卡住≠失败）**，**对回收站内条目 `InvokeVerb('delete')` 会把它再回收一次**、生成 0 字节 `$R*.tmp`+200 字节 `$I*.tmp` 退化垃圾致条目数反增，还会堆出「N 个正在运行的操作」窗口堵死清理（发 `WM_CLOSE` → 点「是(&Y)」清队列）。停用安全软件属禁止操作，绕通道不绕策略）
| 用 PowerShell `Select-String` 正则判「某文件/素材是否被引用」，得到「无命中」并据此删/移了文件；或要判断某目录能否从工作区移出 | `03-通用/03-调试与验证/踩坑-PowerShell正则反斜杠转义假阴性误判文件引用致误移活体素材.md`（`verified` 2026-12-16：`Select-String -Pattern '...\\\\clips'` 因 PowerShell 字符串 + .NET 正则双层转义叠加而**假阴性**，据此判定 CapCut 草稿「没引用 clips」把 334MB 素材移走，改用 `[regex]::Matches($t,'05_第一集精讲/clips/')` 才发现实际引用 16 处。判「文件是否被引用」路径分隔符一律用正斜杠或 `-SimpleMatch`；活体依赖移出前必须回读验证；与 bash 内联 Python 转义坑互补——那条是 bash→Python，本条是 PowerShell→.NET 正则层） |
| 开/关 DeepSeek Harness 弹黑色命令框、停在「请按住任意键继续」必须按键；或自建的启动守卫 bat 在 GUI 起来前卡住不放 | `03-通用/03-调试与验证/踩坑-DSH启动弹黑框等按键-守卫pause叠加遗留中间态目录.md`（`verified`：两层叠加＝守卫脚本对 rc=2 用 `pause` + 可见普通窗口，且它自己 `rmtree(..., ignore_errors=True)` 删不掉的 `.__guard_bak` 被同一脚本判成待人工确认。修法＝删 pause、输出重定向日志、`wscript` 里 `sh.Run bat,0,False` 隐藏启动且快捷方式 `WindowStyle=7`、中间态改「相对路径+大小+小文件 SHA256 全覆盖」判冗余后自动清、`--popup` 只在真有问题时弹中文框。验收：运行中 `Get-Process cmd,powershell` 的 `MainWindowHandle` 全 0） |
| 每次启动 DeepSeek Harness 都弹「内核/插件版本对齐失败」，或 `dsh_kernel_sync.py` 一直报 `[安装] 退出码=1` / `[失败] 装完仍有包不对`；`corepack pnpm --version` 报 `Cannot find module ...\node_modules\corepack\dist\corepack.js` | `03-通用/03-调试与验证/踩坑-Node26不再自带corepack致包装器死链-改用运行时内置pnpm.md`（`verified` 2026-12-16：真因不是配置——**Node 26.x 官方安装包不再自带 corepack**，`node_modules` 只剩 `npm`（16.x 还带），`D:\node-global\corepack.cmd` 硬编码指向的 `corepack/dist/corepack.js` 根本不存在 ⇒ 守卫每次 install `MODULE_NOT_FOUND`、8 个 `@deepseek-ai/dsh-*` 永远停旧版遮蔽新内核。判据＝`Test-Path` 包装器目标文件（目标不存在≠路径拼错）+ `ls <node>\node_modules` 看有没有 `corepack`。修法＝守卫改用**应用自带 pnpm**（`resources/runtime/primary-runtime/dependencies/pnpm/bin/pnpm.mjs`，`node pnpm.mjs install --no-frozen-lockfile`）；改完必须造漂移验（把 overrides 改回旧值，期望 rc=1 自动修回，而非只测当前已对齐返回 0）） |
| DSH 插件「整体消失」：自己注册的 agent 工具调不到、client slot 按钮不见、profile 依赖与源码都正常，重启也不恢复 | `03-通用/03-调试与验证/踩坑-DSH插件package.json带BOM致整包被内核静默跳过.md`（`verified`：PowerShell 5.1 `Set-Content -Encoding UTF8` 给插件 `package.json` 加了 `EF BB BF`，内核 `loadProfileDirectory` 的 `JSON.parse` 抛 `SyntaxError: Unexpected token '` → 按设计把该 bundle 丢进 `skippedBundles` 且只写 stderr（GUI 启动没人看），bundle patch 整层不入组合。查法：`ELECTRON_RUN_AS_NODE=1` import `app.asar/dsh/node_modules/@deepseek-ai/dsh-app-boot/lib/index.js`，调 `loadProfileDirectory(...,{userLayer:false})` 看 `skippedBundles`／`composeEntries` 条目数；修法：`[System.IO.File]::WriteAllText(..., UTF8Encoding($false))` 去 BOM 并复检首三字节） |
| 预设里明明配了 `tool-subagent`，会话却调不到 `subagent` / `subagent_fork` 工具；或 `plugin_manager list_bundles` 报 `error.code: "incompatible-version"`（profile 里装着旧内核同名包） | `03-通用/03-调试与验证/经验-DSH装插件与删provider的四个动作点.md` 的「2026-11-22 补」节（`verified`：`node_modules` 里 `@deepseek-ai/dsh-tool-subagent@0.2.2-rc.3` 的 peerDeps 把 `dsh-agent/dsh-llm/dsh-session/dsh-subagent/dsh-tools/dsh-system-prompt/dsh-session-projection` 全钉 rc.3，遮蔽 asar 内 rc.5 ⇒ 版本门禁不过、两行插件激活失败。修法＝**先 `remove_bundle` 再 `install_bundle` 并显式带版本**（这些包 npm `latest` 是占位 `0.0.1-rc.1`，真版本在 `next`/`alpha` tag）；装完必须**新开会话**才见新工具） |
| 升级带原生依赖的 DSH 插件时 pnpm 报 `[ERR_PNPM_EPERM] [importPackage ...\@img\sharp-win32-x64] ... rename ..._tmp_ -> ...`，而 `plugin_manager` 说是 `kind: "permission"`「DSH 写不了 profile 目录」 | 同上文件「2026-11-22 补」节第②条（`verified`：**不是权限问题**——同目录 `Rename-Item` 成功、`Remove-Item` 失败，锁的持有者是运行中的 DeepSeek Harness 进程（`libvips-42.dll` / `sharp-win32-x64-0.35.5.node` 已映射）。修法＝把被锁目录**改名挪开**再让 pnpm 往原路径装新份，`.bak-*` 重启 DSH 后删。判真假权限用「能改名但不能删」） |
| DSH 宿主升级后（如 0.2.2-rc.5 → 0.2.3.0 / 内核 `0.2.3-alpha.2`）装插件报 `incompatible-version`，或升级后某个第三方插件界面整块消失 | `03-通用/03-调试与验证/经验-DSH装插件与删provider的四个动作点.md` 第 12 节（`verified` 2026-11-23：①`latest`/`next` tag 都追不上内核，只有显式 `@0.2.3-alpha.2` 能过版本门禁，先 `remove_bundle` 再 `install_bundle` 带全版本；②升级器会把第三方 bundle 留成 `enabled:false, installed:true`（本次 `dsh-better-sidebar`），用 `plugin_manager set_bundle {target, enabled:true}` 一行恢复，不必重装；③`@img/sharp-win32-x64` EPERM 每次升级都会再犯，改名挪开后重装，`.bak` 要关 DSH 才能删） |
| DSH 右侧边栏插件（如 `dsh-better-sidebar`）**所有**功能报错，面板只显示一句裸 `HTTP 400`（还有「复制路径 / 在资源管理器中打开 / 重试」三按钮），换个盘符/换到工作区内也一样；或接口探测发现 `/sidebar/api/*`、`/sidebar/bundle/*.js` 一律 **400 且 body 为空** | `03-通用/03-调试与验证/踩坑-DSH插件全路由返回400空body是调用了被移除的requestRejection.md`（`verified` 2026-11-30：插件 `lib/index.js` 的 `const fence = (req) => ctx.connection.requestRejection(req) === void 0;` 调用了内核已移除的 API，抛 `TypeError` 后被 web 层唯一兜底 `dispatch().catch(...)` 吞成 400 空 body。**核心判据：插件自己的错误一律返回 JSON 信封，所以「400 + 空 body」等于请求没进 handler，别去查路径和权限。** 判兼容看 `engines.dsh` 不看 `engines.node`；修法=升级插件并同步 `package.json`/lockfile 后热重载。**若插件最新版也没修、只能手改源码，则热重载无效（ESM 模块缓存不会重新 import 子模块），必须重启客户端**；同坑还可表现为 `503 authentication unavailable`（memsearch 自己加了 `typeof` 判断）。自检：`G:\AIrenwu\02_项目代码\dsh-tools\dsh_plugin_version_check.py` 一条命令扫全 profile） |
| 自检/审计工具报的 WARN 里混着「已在登记表/protected/白名单里声明要保持原样」的对象，想清零又不想删保留项 | `03-通用/03-调试与验证/规则-自检WARN指向已声明例外应让工具识别声明而非删保留项.md`（`verified` 2026-12-16：正解是让脚本**读取它自己引用的例外声明**来豁免已声明项、未声明违规仍报警（比原来更严、不动保留内容）；功能必需的写死（回收站原始删除路径前缀、检测历史残留的正则）是数据/语义本身，用 `historicalDataScripts` 白名单登记保留，别改相对路径；**归零后必须对抗测试证没放宽**——故意造一个未登记违规，确认工具仍报 WARN/FAIL） |
| Wallpaper Engine 弹「Steam 连接无法初始化」但 Steam 明明在运行且已登录；或想让壁纸引擎开机自启别抢在 Steam 前面；或想清 Steam 游戏安装目录里的缓存/日志 | `03-通用/03-调试与验证/踩坑-Steam自动更新重启期间启动WallpaperEngine报Steam连接无法初始化.md`（`verified` 2026-12-17：WE 启动撞上 Steam 自动更新重启的离线窗口，Steam IPC 失败不重连，重启 WE 即恢复；自启改 Run 项调 `脚本库\07_机器修复与clash清理\wait-steam-then-wallpaper.ps1`，等 `connection_log.txt` 的 `[Logged On,` 时间 ≥ 当前 `steam.exe` StartTime 再拉起；清理前查 `D:\steam\depotcache\431961_<manifest>.manifest`，`ui\uicache` 与日志不在清单才可删） |
| 多会话共用工作树，要提交的 README/_索引 等共享文件里混着别的并发会话尚未提交的内容，不能整文件 `git add` | `03-通用/03-调试与验证/规则-多会话共享索引用干净blob暂存只提交自己的改动.md`（`verified` 2026-12-16：`git show HEAD:` 取基线→Python 只叠加自己的改动（逐条 assert 锚点）→`git hash-object -w` + `git update-index --cacheinfo 100644,<sha>,<path>` 把干净 blob 写进暂存区，**全程不碰工作区文件**；暂存 diff 只含自己改动、提交后工作区仍 M（他人内容原样）；分不清归属先问别整文件提交；遇 `index.lock` 先查活 git 进程别删锁；共享索引的裸 CR（0x0D）断行要字节级修，`splitlines()` 会把 `\r` 当换行） |
| 某域名直连一律超时、走代理秒回 | `踩坑-虚拟网卡空metric抢走默认路由致域名假超时.md` |
| 当前是哪块网卡抢了默认路由 | `规则-默认路由抢占网卡已换为RadminVPN.md` |
| 面板「连接失败 / 耗时 1ms」 | `踩坑-AI面板连接失败耗时1ms是没填密钥而非网络.md` |
| AI 客户端卡「思考中」、切路由无效、用量看不到 | `踩坑-第三方Claude客户端自带服务商配置切全局路由无效.md` |
| 插件报「搜索没跑完」、只在中文 Windows 上失败 | `踩坑-中文注册表值触发PS兜底且param不绑定致插件查不完.md` |
| xlsx 在 Excel 里行高被裁字、文字重叠 | `踩坑-openpyxl写的xlsx在Excel里行高被裁字.md` |
| Excel 打不开整本 xlsx、报 `0x800A03EC` | `踩坑-xlsx字符串以等号开头致Excel打不开簿.md` |
| Windows 新窗口居中、托盘图标取证、DPI-aware | `规则-Windows新窗口默认居中只能常驻监视器.md`、`踩坑-Win11托盘图标在独立溢出窗口且取证须先设DPI-aware.md` |
| 双击 .bat 报 `'某字' is not recognized`、批处理里中文脚本名被拆成多个命令、或 .bat 里出现 `'EVEL"' is not recognized` 截断行 | `03-通用/03-调试与验证/踩坑-中文文件名bat在chcp65001下被逐字拆开且LF结尾会截断行.md`（`verified`：中文**文件名**在 `chcp 65001` 后被 cmd 逐字拆 token，且 `.bat` 若以 LF 结尾会在怪位置断行。修法＝被调用脚本改 ASCII 名、用 `[System.IO.File]::WriteAllBytes` 写 CRLF、桌面入口改用 `.lnk` 快捷方式） |
| 某个进程杀完几秒又起来、`Stop-Process -Force` 对它无效、自动化脚本总报「没关干净」 | `03-通用/03-调试与验证/踩坑-Chrome原生消息宿主进程杀不死且自愈重启.md`（`verified`：查父进程命令行——出现 `chrome-extension://` 与 `\\.\pipe\chrome.nativeMessaging.in/out` 就是 Chrome 原生消息宿主，监管者是浏览器扩展不是应用，杀不掉也别杀；判「关干净」只认主程序 `main_proc`） |
| 脚本驱动 MSVC / vcvars / qt-cmake | `踩坑-脚本驱动MSVC时vcvars传参与qt-cmake不透传build.md` |
| 缩放/适配后窗口或控件"该缩的没缩"，框比原图大就原样返回 | `踩坑-同一函数既当不放大守卫又当按框缩放致该缩的不缩.md` |
| 休眠/关机收尾窗口里 taskkill /F 杀不掉进程，代理软件残留 | `踩坑-休眠挂起窗口内taskkill子进程杀不掉进程致代理残留.md` |
| 唤醒后没人拉起应用（收尾被休眠冻结、唤醒广播丢失） | `踩坑-休眠冻结收尾致唤醒广播丢失须主动补唤醒.md` |
| 唤醒后代理软件在跑但全机没代理（ProxyEnable 没自动开回） | `踩坑-代理软件重启后不自动恢复系统代理开关唤醒须补开.md` |
| 关机被取消后桌面没代理/应用没了（收尾已提前做） | `踩坑-关机被取消WM_ENDSESSION为假须还原已做的收尾.md` |
| 测试触发真实收尾动作，把系统代理关了/真杀了进程；或 e2e 脚本把用户真实窗口挪了 | `踩坑-测试触发真实收尾动作关掉系统代理.md` |
| 测试断言"日志 mtime/大小不变"偶发失败，其实什么都没坏 | `踩坑-断言活文件mtime大小不变必假失败.md` |
| CTest 全绿但构建树里仍有 LastTestsFailed.log，按它判当前红绿 | `踩坑-CTest全绿后LastTestsFailed残留致红绿误判.md`（`verified`：成功运行不清该文件;判本轮只认 stdout 与 LastTest.log mtime） |
| grep 审查报「未实现/无白名单/死组件/行数少一」，回源码却发现都做了 | `踩坑-静态审查grep四类误报与hex无表头清单统计口径.md`（`verified`：camelCase、前导斜杠、组件自身 id、hex 无表头四类误报） |
| 批量审文档报「路径不存在/表名不对/条数不符」，逐条回源码后大多不是错 | `踩坑-教学文档批量静态审查四类假阳性与端口路由口径.md`（`verified`：待新建、反例、`views/components` 简写、样例表被当条目四类假阳性；真错只有端口与前端路由） |
| 前端页面打不开、地址该不该带 `#/`、路由前缀是 `/mes` 还是 `/qms` | `踩坑-教学文档批量静态审查四类假阳性与端口路由口径.md`（`verified`：真值读 `vue.config.js` 的 `devServer.port`；`sys_menu` 按父链逐层拼接，目录 path 也参与；前端路由 ≠ 后端接口前缀） |
| 居中/留白数字假不对称，差 8px/16px 这种干净小数 | `踩坑-可见框与真实矩形差8px致留白数字假不对称.md` |
| 杀软「断网修复」清零系统代理；判代理端口别加 -State Listen | `踩坑-杀软断网修复清零系统代理且StateListen过滤假报端口死.md` |
| GitCode/AtomGit 令牌是否有效（存了≠有效），要零副作用活验 | `规则-GitCode令牌只读活验用api-v5用户端点.md` |
| GitCode 仓库列表抓不到／匿名 API 400 点名 private-token／gitcode.com 直连超时 | `踩坑-GitCode合并AtomGit后repos接口要private-token头且直连超时走7890.md` |
| 两端仓库对齐写操作／GitCode 建仓改简介改公开删仓／gh 改公开被拒或删仓 403／GitHub git push 连接被重置／中文简介变问号 | `规则-两端仓库对齐写操作GitCode增删改UTF8字节body与gh改公开删仓scope.md` |
| 公开仓历史脱敏／清历史手机号邮箱／filter-repo 重写／force-push 被拒 cannot lock ref／历史重写后守护推回旧历史 | `规则-公开仓历史PII清洗用filter-repo镜像克隆法.md` |
| gh api 探活报 404「仓库不见了」、或 422 缺 name | `踩坑-ghapi带-f默认POST致探活404误判仓库已删.md` |
| GitHub 大包推送报 curl 56 / 中途被重置，ls-remote 却正常 | `踩坑-GitHub大包推送被重置需分块推送.md` |
| 新 Gitee 账号要在这台机器登录/存令牌，或本地仓库要一次 push 推三端（GitHub+AtomGit+Gitee） | `03-通用/03-调试与验证/经验-Gitee新账号凭据与三端推送配置.md`（`verified` 2026-12-20：先 `credential.https://gitee.com.provider=generic`；令牌用 `git credential approve` 存 Windows 凭据管理器不进对话/日志；三端用 remote `pushurl` 列表，启用前逐端 `ls-remote`，别用 `--dry-run` 探测） |
| Gitee API 建仓后设公开/改默认分支报错（422 空仓库不支持设置为公开仓库 / 400 name is missing）；push --mirror 后默认分支不是 main；mirror 推送报 deny updating a hidden ref | `03-通用/03-调试与验证/踩坑-Gitee建仓空仓不能设公开且镜像带refs-pull被拒.md`（`verified` 2026-12-20：空仓一律私有，先推内容再 PATCH 公开；PATCH 用 JSON body；默认分支被先推分支占用要 PATCH default_branch；refs/pull 被拒不影响真实 refs） |
| git add -A 后出现 `warning: adding embedded git repository`；或 commit 报 `Author identity unknown` exit 128 | `03-通用/03-调试与验证/踩坑-嵌套git仓库被add成gitlink与无本地身份致commit失败.md`（`verified` 2026-12-20：带 .git 的目录只成 gitlink，`git rm --cached -r -f` 撤出暂存不动工作区；仓库缺 `--local user.name/user.email` 就补上） |
| 目录重构改名后 `.gitignore` 里的隐私排除路径静默失效、隐私素材面临被推进公开仓库 | `03-通用/04-工程规范与安全/踩坑-目录重构改名后gitignore隐私规则失效会推入公开仓库.md`（`verified` 2026-12-20：改名后逐条 `git check-ignore -v <新路径>` 实测；大批量 add 前看未跟踪规模与最大文件） |
| 设了 VSLANG=1033 但 `cl.exe` 仍输出中文诊断 | `踩坑-VSLANG1033未把MSVC诊断切成英文.md`（`verified`：本机只装中文 2052 语言包、无 1033 资源，VSLANG 只在已装语言间切换；真修复是装英文语言包） |
| 脚本导出 Excel 区域 PNG 是空白（几 KB）、或报 `Unable to find type [System.Drawing.Image]` | `踩坑-Excel区域贴Chart导出空白PNG改用剪贴板或PPT导出.md` |
| 表格中文标点跑行首、KOC/DOU+/18–35 被折行切碎 | `踩坑-Office不守中文禁则且PPT二次折行切词需预断行.md` |
| 强杀 FlClash 后全机断网、端口不监听 | `踩坑-FlClash强杀后停未运行不自动起核心且系统代理悬空致全机断网.md` |
| 关掉 FlClash/开机后全机断网、系统代理开关悬空指死端口 | `修复-FlClash关闭后悬空系统代理的常驻守卫与自动运行.md` |
| 想一键修复网络／想安全关掉 FlClash 又怕断网（脚本写死旧端口与服务） | `工具-网络一键修复v2与安全关闭VPN脚本.md`（`verified`：判端口死活只用真 TCP，`Get-NetTCPConnection` 的 `State` 会有 `空/0` 伪行按它过滤必假报端口死；端口没通时**不许**把 `ProxyEnable` 写 1） |
| 用 curl 验系统代理是否生效、结论忽好忽坏或与浏览器相反 | `踩坑-curl不读Windows系统代理致验代理全测错.md`（`verified`：curl **完全不读** WinINET 系统代理，只认 `HTTP_PROXY`/`HTTPS_PROXY`/`ALL_PROXY` 环境变量；不带 `-x` 的 curl 永远在直连。验系统代理必须用 .NET `WebRequest` **不赋值 Proxy**（`$req.Proxy=$null` 是禁用代理），返回 `Via` 字段看实际走了哪个代理；死端口对照下 .NET 000 而 curl 200 即为铁证） |
| 想从 DeskBox 盒子里一键开/关 VPN、或脚本入口要带自定义图标 | `工具-网络工具箱四脚本与DeskBox图标入口.md`（`verified`：开代理必须先验端口活着才写 `ProxyEnable=1`，关代理必须先把开关置 0 再停进程；cmd 里的中文 `.ps1` 路径在 GBK 代码页必失败，一律用 ASCII 名；`.ps1` 无 BOM 提权时连日志都不写；ICO 不能写 PNG 帧；DeskBox 不监听目录变化，新建条目要重启 DeskBox） |
| IPv6 能解析出 AAAA 但完全连不通、`ping -6` 报 General failure | `踩坑-IPv6有AAAA无通路的真开关是网卡绑定而非Tcpip6服务.md`（`verified`：真开关是网卡 `ms_tcpip6` 绑定，`Tcpip6` 服务 Stopped/Manual 是正常态；`DisabledComponents=0x8` 不禁用原生 IPv6） |
| 程序报「无法连接服务器」但 ping 正常、Tcpip 事件 4231 短端口耗尽 | `踩坑-临时端口耗尽4231真因是动态池16384加TIME_WAIT120秒.md`（`verified`：动态池 16384 + TIME_WAIT 120 秒所致，不是连接泄漏；四条 dynamicport 一起扩到 10000 起 55536 个 + `TcpTimedWaitDelay=30`；别设 `MaxUserPort`） |
| FlClash 升级后 sc 报 1060 服务未安装、allow-lan=false 写了但 LAN 仍可连 | `踩坑-FlClash升级0.9.5删helper服务与allow-lan覆写键未生效.md` |
| 防火墙三个 profile 全关想开启、又怕断远程/断局域网 | `修复-Windows防火墙长期全关后安全开启与远程工具放行.md`（`verified`：`state on`+`firewallpolicy blockinbound,allowoutbound`+按程序/接口放行+开丢包日志；`logging blocked` 参数名是错的，正确 `droppedconnections`；杀软在跑≠接管防火墙） |
| 卸载软件后复扫，`Remove-NetFirewallRule` 报「拒绝访问」、`netsh advfirewall firewall delete rule` 报 requires elevation；防火墙里还留着指向已删 exe 的「允许入站」规则 | `03-通用/03-调试与验证/踩坑-删防火墙规则报拒绝访问-普通令牌下netsh与NetSecurity都须提权.md`（`verified` 2026-12-15：普通令牌无 elevated token，两种命令必失败，`IsInRole(Administrator)=False` 即定性；修法＝删除+复查写临时 `.ps1`（UTF-8 BOM+CRLF）→ `Start-Process powershell -Verb RunAs -PassThru -Wait -File` 提权跑 → 日志回读 → 复扫 0 条；只按 DisplayName 精确匹配，别通配；该规则属卸载残留第 7 类，见 `踩坑-NSIS卸载器返回0仍留更新器缓存协议键与ProgramData日志.md`） |
| Postman「Something went wrong」崩溃屏、网络恢复后仍不复活 | `踩坑-Postman启动瞬间云端断网致崩溃屏且网络自愈后不自恢复须重启.md` |
| 热点上开 DoH 后解析反而 27–32s | `踩坑-DoH在UDP受限手机热点反而劣化须回退DHCP.md` |
| 手机正常电脑断、Wi-Fi 约 6s 硬断 | `踩坑-MediaTek WLAN扩展mtkwlex卸载重载致Wi-Fi硬断手机正常电脑断.md` |
| 导出 QQ 群成员成班级名单 | `规则-QQ群成员名单用无障碍树加滚动采集并拆姓名手机号.md` |
| 抖音聊天 PC 闪退/群消息采集/开群导航/OCR 提取/去重 | `规则-抖音聊天PC群采集GUI事实与启动链.md` |
| npm 报 E404、包名在等宽字体里分不清 `mysq12`/`mysql2`、报错域名与配置的镜像不一致 | `踩坑-npm报404包名肉眼难辨mysq12与mysql2须读debug日志.md`（`verified`：判据只认 `npm-cache\_logs\*-debug-0.log` 的 `http fetch GET 404` 行；一条 install 里一个包 404 会让整条回滚） |
| WebView2/Tauri/Pake 壳应用点了「下载」全盘找不到文件 | `踩坑-壳应用点下载找不到文件先查WebView2的History下载表与真实Downloads目录.md`（`verified`：`downloads` 表 0 行＝从未下载；本机真实 Downloads 是 `G:\NDM下载`，`C:\Users\Admin\Downloads` 不存在） |
| 按截图目视坐标裁原图裁到全黑/无关区域 | `踩坑-Read显示图是缩放版按显示坐标裁原图必裁错.md`（`verified`：Read 显示层等比缩放，定位先像素扫描再裁、最后目视） |
| venv 报 `did not find executable` / `Failed to import encodings` | `踩坑-venv的base解释器被清空致整个venv静默报废.md`（`verified`：查 pyvenv.cfg home 完整性；旧诊断有时效；dev 依赖用 uv pip 补） |
| 命令行 hvigor 报 `00303217 Invalid value of 'DEVECO_SDK_HOME'`；或 BUILD SUCCESSFUL 却 exit 1 | `踩坑-DevEco命令行hvigor两坑-缺SDK环境变量报00303217与unsigned警告致假exit1.md`（`verified`：补 DEVECO_SDK_HOME/hwsdk.dir；红绿只认 stdout 的 SUCCESSFUL/ERROR 行，不认退出码） |
| 安卓模拟器里游戏启动即崩、ApkStart 报「缺少设备原生库…会自动切换兼容镜像重试」 | `99-收件箱/踩坑-易盾加固游戏在非白名单安卓模拟器必崩且缺原生库文案是误判.md`（`needs-review`：真栈 `com.netease.nis.wrapper.MyJni.load` 的 `UnsatisfiedLinkError` 且**无 dlopen/linker 错**＝易盾反作弊白名单拒绝，非缺库；白名单只放行 MuMu/雷电，换镜像/改翻译层/伪装属性/假 MuMu 包名均无效，硬特征 hypervisor CPUID/ranchu 改不动） |

| uni-app H5 下拉刷新判「指示器已停止」用 display/height 恒真；或刷新后分页请求旧页码跳中间页 | `踩坑-uni-appH5刷新指示器绝对定位隐藏与reload未重置pageIndex致分页取证误判.md`（`verified`：uni-page-refresh 绝对定位移出视口，判 rect.bottom>0；reload() 不重置 this.pageIndex → 刷新后触底请求旧索引+1；取证抓 postData 序列，null=预检 OPTIONS） |
| 怀疑「装了两个相同程序」（开始菜单/任务栏出现新旧名两个入口），或应用自更新后改名留旧入口；或想改 Trae CN 默认启动 IDE/Agent 模式 | `踩坑-TraeCN自更新改名留旧快捷方式致开始菜单两个Trae实为同一程序.md`（`verified`：Trae CN 3.4.20 自更新 TraeCode CN→TRAE CN 新增 lnk 不删旧，两 lnk TargetPath 同指一个 exe；判重看进程 Path/卸载注册表/lnk TargetPath 三清单，不看图标数；清理删重复 lnk、保留用户固定/可见的那个（改 lnk 文件名会坏开始菜单磁贴，用户要改名先告知重固定）；默认启动模式用设置 window.startupWindowType=agent/ide，非 CLI 参数；本机已执行：删新留旧→改名 TRAE CN→默认 agent） |
| 要让 AI/脚本剪 CapCut（国际版）视频、生成草稿、加离线字幕；或 pip 装 vosk 挂起不动 | `03-通用/03-调试与验证/经验-CapCut国际版草稿自动化-pycapcut建草稿与vosk离线字幕.md`（`verified`：pycapcut 0.0.4 建草稿文件级断言通过；vosk small-cn + SAPI TTS 自测逐字命中；装库用自带 3.12 别用 3.15；CapCut 首页识别已过，时间线待补；v2 补转场/音频轨/旁白去停顿；v3 整片审查法；v4 转场总时长不变语义 + settb 坑 + 不依赖编辑器的 ffmpeg 成品导出；v8 既有草稿文件级细节优化/黑尾裁剪/首页 Enter 白窗僵尸恢复；v9 纯手写 JSON 造多轨讲解工程（图片须放 materials.videos 且 type=photo、字体用安装包自带 zh-hans.ttf、文字素材 deepcopy 模板改 content、口播留空隙压提示、Path.replace 陷阱）） |
| 微信收到的视频/音频过一阵消失、脚本报找不到文件 | `03-通用/03-调试与验证/经验-微信msg-video临时文件会被自动清理-收到媒体立即备份.md`（`verified`：msg\video 临时缓存自动清理，收到立即备份原件或抽音轨） |
| 给 XD 课件/原型加拖移（drag）跳转，或校验器对 XD 自己存的文件报 `unknown action 'auto-animate'`/symbol 键 `matches NO node` | `03-通用/03-调试与验证/经验-XD拖移auto-animate落盘格式用亲笔样本定案与校验器盲区.md`（`verified`：落盘 drag=`triggerEvent:"drag"`+`action:"auto-animate"`（独立 action，transition 残留 dissolve 被忽略）；无先例用活缓存 `%LOCALAPPDATA%\Packages\Adobe.XD_pc75e8sa7ep4e\LocalState\<hash>\interactions.json` 或用户另存文件的亲笔条目定案；校验器 FAIL 先跑未改动基线区分盲区，修后负例证没放水；xdpatch spec 加 `autoAnimate:true`） |
| 给 XD 组件加「点击切换状态」、克隆 kit 母版做自有组件，或校验器对纯状态文件报 `unknown action 'state-transition'`/母版组 id 误判 | `03-通用/03-调试与验证/经验-XD组件状态与state-transition落盘格式及校验器扩展.md`（`verified`：默认状态=母版 group.children、非默认=meta.ux.states[]+syncMap、实例=syncRef 树+syncMap+localTransform；点击切换=state-transition 双重表示（节点 meta.ux.interactions + interactions.json，guid 一致、destination∈本源 symbol 状态 id）；克隆 kit 母版全量改 id 交付自有组件；validate_proto/inter_probe 已扩展支持状态，未改动基线也 PASS；格式详见 tools\xd\SCHEMA.md §16） |
| 做 XD 原型觉得不好看/暗色不搭/交互生硬；要按主流 APP 做浅色主题与 Auto-Animate；或 XD 启动不了 | `03-通用/03-调试与验证/经验-XD原型浅色重构与自动动画工作流.md`（`verified` 2026-12-21：固定两步=先查主流同类 APP 定浅色样式（浅底+白卡+细边框+单一主色+预渲染渐变/光晕/浅色素材），再补主流交互；`xdgen` 只写普通过渡，Auto-Animate 走 `xdpatch --spec *_auto_spec.json`，每个状态画板保留一条普通入口否则 probe 判不可达；XD 是 UWP 包用 `shell:AppsFolder\Adobe.XD_pc75e8sa7ep4e!App` 启动） |
| XD 的 PIL 联络表/配图标题压副标题、按钮/卡片文字下移，但 XD 里看着正常 | `03-通用/03-调试与验证/经验-xdgen渲染预览文字下移是基线语义差异用faithful_render.md`（`verified` 2026-12-22：`xdgen.render_artboard` 把点文本 y 当顶边，与 `label()` 的基线约定（y_top+0.82×字号）不符 → PIL 预览文字下移，属预览器问题不是设计问题；出图用 `faithful_render.py`（点文本 `anchor='ls'` 按基线、区域文本 w/h 按顶边），重渲染联络表与登记表配图后目检通过） |
| 用 Word COM 在官方 .doc 表格模板里插图/分页/导 PDF：图被拉长、表格被拆出空白页、保存后导 PDF 卡死 | `03-通用/03-调试与验证/经验-WordCOM填doc兼容模式表格-插图宽高分页与PDF分会话.md`（`verified` 2026-12-22：.doc 兼容模式 `LockAspectRatio` 不可靠，按像素比显式设宽高；表格里 `InsertBreak(7)` 会拆表，改用段落 `PageBreakBefore=-1` 并压缩空段行高让签名同页；`SaveAs2(.doc)` 后同会话 `ExportAsFixedFormat` 卡死改独立 COM 会话只读打开再导出；只改工作副本，原件 hash 未变） |
| XD 报告里 interactions=369、validate_proto=377、inter_probe=369 三个数字对不上 | `03-通用/03-调试与验证/经验-XD交互数字口径-probe369与validate_proto377的区别.md`（`verified` 2026-12-22：源 JSON 248 普通+121 auto=369、probe targets=369、validate_proto passed=377（含 @artboard/热区展开校验项）是不同口径；报告分列「377 校验项（121 auto-animate）/369 targets」，别混成交互条数矛盾） |
| CC Switch 报 claude「不是内部或外部命令」、claude/codex/pi「另有 1 处安装」、装了 Antigravity 却显示未安装、顶部「系统环境变量冲突」横幅 | `03-通用/03-调试与验证/踩坑-CCSwitch判claude无法运行且反重力不识别-陈旧npm前缀遮蔽与进程PATH.md`（`verified`：陈旧前缀 D:\node-global+junction C:\node-global 遮蔽 Roaming\npm、自更新中断留 .old 残骸→备份移走九入口三包；Antigravity 条目只认 agy CLI（官方 install.cmd -d D:\agy\bin 装）；安装枚举只用进程 PATH→注册表实时 PATH 重启 GUI；ANTHROPIC* 用户变量 grep 消费方+备份后删消横幅） |
| 反重力每次启动都要单跑汉化工具、想启动即中文 | `03-通用/03-调试与验证/经验-反重力汉化每次需单跑工具-动态CDP注入与官方一键快捷方式整合.md`（`verified`：普通版动态 CDP 会话级注入→官方 `--shortcut --app` 生成 conhost --headless 一键链，备份后 repoint 开始菜单原 lnk；静态 --patch 仅 IDE 不含会话页；直接双击 exe 仍英文） |
| 反重力汉化工具想启动时自动更新／headless 启动链里检查报错或乱码 | `03-通用/03-调试与验证/经验-反重力汉化每次需单跑工具-动态CDP注入与官方一键快捷方式整合.md`（`verified` 后续：launch.ps1 每次启动比对 GitHub release digest 自动更新、失败回落旧版；conhost --headless OEM936 码页须 curl -o 文件+UTF8 读） |
| PixPin（或类似 Qt/原生截图工具）启动即退、退出码 0xC0000409、pixpin.log 截断为 0、无 WER 转储 | `03-通用/03-调试与验证/踩坑-PixPin启动即崩0xC0000409因截图历史索引损坏改名即修复.md`（`verified`：上次截图 UiRegionDetector 超时崩溃写坏 %LOCALAPPDATA%\PixPin\History\_ScreenshotRecord 索引，启动读它即 __fastfail；整目录改名全新数据能跑⇒数据损坏，逐文件改名隔离定位；修复＝_ScreenshotRecord 改名 .off 保留备份，截图本体 Data 与 Config 不丢；0xC0000409 不走 WER，别因无转储排除崩溃） |
| 「GPT」/ChatGPT/Codex 桌面版（MSIX）起不来、事件日志 0x800701C0「配置运行时遇到错误」、重注册报 0x80073D3C「等待删除」、Remove 报 0x80073D02 DynamicDependenciesInUse | `03-通用/03-调试与验证/踩坑-CodexChatGPT桌面版MSIX框架DynamicDependenciesInUse重启无效需重装新版.md`（`verified`：框架卡动态依赖持久损坏态，**重启往往无效**；重装更新版应用换新框架家族最稳；大 MSIX 用 BITS 下载＋提权 Add-AppxPackage -Path；Store 包不能从松散备份重注册） |
| 终端默认还是 Windows PowerShell 5.1，要升最新 7.x 设默认、旧版能删就删；或提权改注册表 PATH 报「无法写入到注册表项」；或 Windows Terminal 加 pwsh profile 撞重复 GUID | `03-通用/04-工程规范与安全/经验-PowerShell7升级默认-ZIP装稳定路径与终端默认及注册表只读坑.md`（`verified`：7.7.0 已无 MSI 只有 MSIX/ZIP，重自动化用官方 ZIP 解到 `C:\Program Files\PowerShell\7`+系统 PATH 前置保 `REG_EXPAND_SZ`；5.1 是系统组件卸不掉只能隐藏；`Get-Item` 注册表键只读→`SetValue` 必失败，须 `[Microsoft.Win32.Registry]::LocalMachine.OpenSubKey($sub,$true)`；WT 自动生成 PowershellCore 动态 profile GUID 固定 `{574e775e-4f2a-5b96-ac1e-a2962a402336}`，在自动那条上定制并留 `source` 别手动撞；验证按注册表实时 PATH 模拟新进程不信 `$env:Path`） |

| CrossDesk `--unattended-enable` 永远 exit 1 且重定向输出全空；便携版开不了登录前无人值守；安装版 GUI 开着时 enable 也失败 | `03-通用/03-调试与验证/踩坑-CrossDesk便携版开不了登录前无人值守-三层门禁与CLI输出只上控制台.md`（`verified`：三层＝便携编译门禁 kAutostartRequiresElevation=false（autostart_task.h:10-15）、CLI AttachConsole+freopen CONOUT$ 致重定向必空、kClient 租约要求 GUI 完全退出（WM_CLOSE 只缩托盘须 taskkill /F）；identity 在 %APPDATA%\CrossDesk\trusted-devices\ 而非 Local cache；修复＝安装版→首启联网取 ID→杀 GUI→提权 enable→复核 ProgramData\CrossDeskUnattended\status.json 与服务 Automatic） |
| SnugWin 加手机屏报「原主显示器脱离活动桌面，已中止」重启复现；虚拟屏建屏安全中止；SetDisplayConfig/QueryDisplayConfig 返回 87 | `03-通用/03-调试与验证/踩坑-SnugWin加手机屏安全中止实为克隆到达误报-扩展拓扑存库修复.md`（`verified`：克隆到达使物理屏 dedicated 哈希变→EnsureNonCherryIntact 误报；修复＝保持管道连接 Add→纯拓扑旗标扩展→QueryDisplayConfig 原始字节块(topologyId=NULL)回传 SAVE_TO_DATABASE 存库→Remove；清场 RemoveAll 防遗留占位；判到达只比 CCD 活动条数别用 AllScreens；拓扑旗标与存库旗标互斥致 87） |
| CrossDesk 手机菜单「隐私屏异常：Capture changed; privacy screen is being turned off」、隐私屏按钮灰；断开后本机自动锁屏、重连落在锁屏 | `03-通用/03-调试与验证/踩坑-CrossDesk防窥屏CaptureChanged异常-断开自动锁屏致锁屏态重连竞态.md`（`verified`：lock_on_disconnect=true 断开即锁机→锁屏态重连→解锁恢复捕获时后端重启的 capture-stop 通知撞上隐私自动启用→privacy_controller.cpp:171-181 FailLocked；修复＝停 GUI+服务后把 GUI cache config.ini 与 ProgramData\CrossDeskUnattended\shared-identity.json 内嵌 host_config 的 lock_on_disconnect 同改 false 再启；取舍＝断开不再自动锁机；手动锁屏态重连仍可复现上游竞态） |
| 想用脚本直接操控一台运行中的 VMware 客户机；`vmrun` 任何命令都报 `A password is required for this operation`；SMB 445 通但 `net view` 报 `System error 5`；客户机 3389/5985/22 全关；又不能抢宿主前台 | `03-通用/03-调试与验证/经验-加密VMware虚拟机绕过vmrun密码墙用自带VNC做全量键鼠操控.md`（`verified`：`vmx.encryptionType="partial"` 时 vmrun/`*-InGuest` 全线不可用，改走 VM 自带 `RemoteDisplay.vnc`（127.0.0.1:5901）+ 自写 RFB（`D:\AI-Tool-State\vm-guest\vncctl.py`，shot/type/key/combo/click/move）。三坑：VMware 忽略 SetPixelFormat、固定下发 32bpp 小端 **BGRX**（按 xRGB 解整屏发黄）；`_ : " ! ?` 等 keysym 被**静默丢弃**→自建 SHIFT_MAP 补 `Shift_L=0xFFE1`；点击坐标须**现截图现换算**（2358x1398 ÷ 1600 ≈ 1.47375，分辨率会变）。协议：RFB 矩形头 12 字节、`FramebufferUpdateRequest` 10 字节。宿主↔客户机文件走 HGFS 共享文件夹（`H:\VMShare` ↔ `\\vmware-host\Shared Folders\VMShare`）不通 SMB；批量命令写 `.bat` 进共享目录只敲一行启动。发键前必先截图确认焦点） |
| JetBrains IDE 里某插件的 AI 面板报「Saved Node.js path is not available」/记住的 node、python、git 路径已不存在；改完一处仍报同一条 | `03-通用/03-调试与验证/踩坑-IDEA里CC-GUI插件保存的Node路径失效-IDE与插件各存一份须同改.md`（`verified`：同一件事存两遍——IDE 的 `options\nodejs.xml`（`NodeJsLocalInterpreterManager`）+ 插件写进 `options\other.xml` 的 PropertyService 键 `claude.code.node.path`，卸载 Node 24（`D:\Node.js`）后两份同时成死链；只改 XML 会被 IDE 回写，须再在面板里点「保存」；同机 PyCharm 有同名 `nodejs.xml` 一并改；`C:\...\Roaming\JetBrains` 与 `D:\DevCache\AppData-Roaming\JetBrains` 是同一份（junction）；验收只认 `idea.log` 的 `Saved manual Node.js path` / `Environment check passed for claude` / `Using configured Node.js path … (v26.13.1)`，不认红字消失） |
| magpie 插件「全部更新」失败，日志见 `registry.npmmirror.com` 404 后 jsdelivr / raw.githubusercontent.com 连接被强制关闭；或想判断是包不存在还是网络问题 | `03-通用/03-调试与验证/踩坑-magpie插件更新失败-404是未发布真断点是jsdelivr与raw被重置.md`（`verified`：npmmirror 与 npm 官方**都 404** 才算「未发布」，属业务性未命中；真断点是回落 CDN 被重置，换域名到 fastly/gcore/testingcf/jsd.onmicrosoft.cn 或 gh-proxy 可取同一份 tgz；换 IP 无效必须换域名；curl 的 schannel 报错用 Node fetch 复核） |
| Cheat Engine 启动弹 `module 'xmlSimple' not found`，报错路径里中文全变 `???`；或任何按安装目录找 Lua 模块的软件启动报模块找不到 | `03-通用/03-调试与验证/踩坑-CheatEngine中文安装路径致xmlSimple模块找不到.md`（`verified`：CE 内嵌 Lua 按安装目录拼 `package.path`，安装路径含中文时被解析成 `???`，`require('xmlSimple')` 失败（`autorun\xml\xmlSimple.lua` 其实在）；装到纯英文路径 `D:\Tools\CheatEngine77` 即正常。判据＝报错路径含 `???` 先怀疑路径编码不是缺文件） |
| magpie「使用 / Agent」页「未设置」区挂着不用的 Agent（如 CodeBuddy、Codex · WSL Ubuntu），想从列表去掉 | `03-通用/03-调试与验证/经验-magpie隐藏未设置Agent用agentsHidden设置.md`（`verified` 2026-12-15：未设置=检测到安装痕迹未接入；清痕迹后重新检测自动消失，仍在装的用 `%USERPROFILE%\.config\magpie\settings.json` 的 `agentsHidden` 隐藏，折叠为「已隐藏的 Agent (N 个)」，切页刷新；源码 `github.com/yetone/magpie`） |
| WSL 里 `which codex` 有输出但一跑报 `exec: node: not found`；或想卸载不再用的 WSL 发行版清空磁盘 | `03-通用/03-调试与验证/踩坑-WSL里which命中mnt-c的npm-shim不等于真装了.md`（`verified` 2026-12-15：命中 `/mnt/c` 的 Windows npm shim ≠ 真装了，必须实跑 `--version`；`wsl --unregister` 卸载后 vhdx 随删、`BasePath` 空目录另行 rmdir） |
| 每轮结束都报 `[& "D:\...\goal-hook.cmd"]: /usr/bin/bash: -c: line 1: syntax error near unexpected token '&'`；或 goal-mode 目标把无关会话也拦住 | `03-通用/03-调试与验证/踩坑-CC-Haha钩子在Windows由bash执行-PowerShell写法报错改cmd.exe双斜杠c.md`（`verified` 2026-12-15：cc-haha 在 Windows 经 `/usr/bin/bash -c` 执行钩子，PowerShell 的 `& "..."` 不认；改 `cmd.exe //c "D:\..."`（`/c` 被 MSYS 路径转换吃成 `C:\`，必须 `//c`）；`D:\AI-Tool-State\goal-mode\state.json` 的 `session_id` 为空 = 拦所有会话，绑回目标会话 id 即可） |
| 本机跑本地大模型（Qwen4-35B-A3B）想上三位数 tok/s；或要一个统一入口给外部软件接；或换 KVMem 档位报「managed service already running」；或迁 WSL/模型到别的盘 | `03-通用/03-调试与验证/经验-Strata5070Laptop复现Qwen4极速方案与默认即最优.md`（`verified` 2026-12-16：单发口径 KVMem 更快 70–78，Strata 只在同会话热透后反超 110–129；参数默认即最优，`--expert-cache` 必须 auto、`adapt-every 0` 是陷阱、Ryzen 不要 Intel 核绑定；两模型收进单控制台 `本地AI控制台.pyw`（18240 统一入口 + 模型 `qwen4-local`，未启动返 503 自动拉起）；同引擎换档必须先 `stop_model()`；迁 WSL 用 `wsl --manage <distro> --move`，迁后同步改 KVMem 配置 Model 路径与 `.wslconfig` 的 `swapFile`） |
| Windows 上 `Rename-Item` 改目录报 `Access denied`、同目录子目录却能正常改名；或进程工作目录扫描无命中 | `03-通用/03-调试与验证/踩坑-Windows目录改名拒绝访问先查资源管理器窗口占用.md`（`verified` 2026-12-16：真因是资源管理器窗口停在待改名目录的子目录、持有目录句柄；用 `Shell.Application.Windows()` 看 `LocationURL`，`Navigate()` 离开后改名成功，别先杀 explorer） |
| 想只把「本地模型」的 Claude Code 会话记录归到 `G:\本地AI工作区` 并按编程类/文学类自动分类；或问会话记录存哪、结束对话会不会自动清 | `03-通用/03-调试与验证/经验-本地模型会话记录按model字段归口到G盘本地AI工作区.md`（`verified` 2026-12-16：记录在 `<配置目录>\projects\<项目>\<sid>.jsonl`，不会因关插件/结束对话自动删；SessionEnd 钩子读 `message.model`，含 `qwen4-local` 且无云端模型名才移到 G 盘并按 cwd+首条消息关键词分编程/文学类） |
| magpie「编辑模型」框接本地千问4 不知道怎么填；或模型最大输出 Tokens 能不能填 4096/8192 | `03-通用/03-调试与验证/经验-magpie模型编辑接本地统一入口的填法.md`（`needs-review` 2026-12-16：供应商本地部署，Base URL `http://127.0.0.1:18240/v1` + 模型代码 `qwen4-local`，API Key 与额外请求参数留空（chat_template_kwargs 是 KVMem 专用、转 Strata 可能不认，推断）；最大输出 4096 稳、上限 8192 取决于后端模式；测试前先启动引擎） |
| 桌面随机黑一下/一卡一卡、切页面也黑一下（Wallpaper Engine 在跑） | `03-通用/03-调试与验证/踩坑-桌面随机黑闪根因是WallpaperEngine锁屏轮换与视频壁纸重绘.md`（`verified` 2026-12-23：两层根因＝WE 锁屏壁纸轮换每约 7–8 秒调 SetImageFileAsync 刷系统锁屏（关 overridelockscreen）+ 视频壁纸持续重绘（换场景类壁纸）；先停 wallpaper64 查 log.txt；切屏黑查 GameDVR_FSEBehaviorMode=2→0） |
| DeskBox 桌面组件盒子全黑不透明 | `03-通用/03-调试与验证/踩坑-DeskBox桌面组件全黑是Acrylic合成失败改Solid.md`（`verified` 2026-12-23：桌面层多窗口 Acrylic/Mica 合成失败回退黑底；改 widgetMaterialType=Solid + widgetOpacity=0.54） |

**前端**（`01-前端/07-表单与交互/`）

| 症状 / 场景 | 记录 |
|---|---|
| 提示条/通知浮层挂几天不消失，被用户当成删不掉的悬浮元素 | `踩坑-浮层提示不自动消散被用户当成删不掉的悬浮元素.md`（`verified`：成功类不弹浮层改页面内留痕；其余 info 4s / error 8s 自动消散；验收截图覆盖操作后 N 秒） |
| `powercfg /list` 只显 2 个方案、注册表里却堆了十几个；或按 `REG_SZ` 读 `FriendlyName` 全空 | `踩坑-电源计划被驱动更新工具复制成同名方案且FriendlyName是REG_EXPAND_SZ.md`（`verified`：判重复要比 `powercfg -query` 归一化后的哈希不是名字；`powercfg -delete` 非提权可用；名字叫 Overlay 不代表是 overlay 方案） |
| 电源/盖子按钮明明设了「休眠」却总变回「睡眠」；或设了休眠但机器从不真休眠（合盖只是亮屏即回、耗电不掉） | `踩坑-电源按钮反复变回睡眠且从不真休眠-S0现代待机未转休眠与组策略硬锁.md`（`verified`：两层问题——值被「设置」App/第三方工具 reset，用 `HKLM\SOFTWARE\Policies\Microsoft\Power\PowerSettings\<设置GUID>` 写 AC/DCSettingIndex 硬锁；真休眠要 `PlatformAoAcOverride=0` + `HibernateAfterTimeout=600` + 重启，因为只支持 S0 的机器按钮进的是 S0 联网待机。查值必须 `powercfg /qh`，`/q` 只显 1 项；LID/PBUTTON/SBUTTON 是 `1=睡眠 2=休眠`，UIBUTTON_ACTION 是 `0=睡眠 1=休眠 2=关机`） |
| Git Bash 里 `cmdkey /list` 只打印用法、像命令坏了 | `踩坑-GitBash调cmdkey的list被MSYS改写成路径.md`（`verified`：`/list` 被 MSYS 当绝对路径改写，加 `MSYS_NO_PATHCONV=1` 或写 `//list` 即恢复） |
| ppt-master 门禁报 bounds 溢出，或 final gate 全绿但 PowerPoint 仍裁字 | `踩坑-ppt-master出片需预留bounds且导出后必须COM导PNG目视.md`（`verified`：按检查器实际文字外框扩区；名义到 720 仍可能被 COM 渲染裁底，必须逐页导 PNG 复核） |
| 所有 workflow 一起 failure，但 job 里 0 个 step、2 秒结束、日志 404 | `踩坑-GitHubActions计费阻断表现为job零step两秒结束.md`（`verified`：`enabled:true` 不代表能跑；真因只在 check-run annotations 的付款文案；判据看 `steps` 数与 `runner_name`，结论只能写「本机通过、云端未验证」） |
| 设了 `HTTPS_PROXY` 但 git 仍连不上，报错 `via 127.0.0.1` 不显示端口 | `踩坑-git按URL写死代理端口端口漂移后env覆盖不了.md`（`verified`：`http.<url>.proxy` 优先级高于环境变量；用 `-c ...proxy=<实测端口>` 覆盖、空值=直连；`--unset-all` 不清 global；TLS EOF 加 `-c http.version=HTTP/2`） |
| Vue3 + Element Plus 复刻若依 Vue2 外观：卡片多出横向滚动条、表格数字被压两行、表头白底行高偏矮、数字比官方宽 | `01-前端/02-CSS与视觉/经验-Vue3复刻若依Vue2外观须补ElementPlus与ElementUI的6条全局样式.md`（`verified` 2026-12-16：Element Plus 与 Element UI 有 6 处默认不同——`.el-card__body` 的 `overflow`（auto→visible，否则叠加 `el-row` 负 gutter 撑出滚动条）、`.el-table__body-wrapper` 的 `overflow-x`（hidden→auto，否则数字压两行）、表头底色/高/字号（`#f8f8f9`/40px/13px）、`td` padding（8→10）、`.cell` padding（12→10）、body 字体族；行高 63→67。另两条非样式差异：排行表不传分页后端默认 10 条、激活标签色由 store `theme` 内联覆盖为 `#409eff` 而非 CSS 的 `#42b983`。判据用 `getComputedStyle` 同视口逐元素比对，不靠肉眼） |

| `encoding/json` 不吃 BOM，日志出现 `invalid character 'ï'` 就是特征码；本机因此长出幽灵重复项、开机恢复一直失效。去掉 BOM 才暴露第二层 `cannot unmarshal string into Record.display_name` ⇒ 判据是「这条日志不再出现」，不是「文案变了」。给 Go 的配置不能有 BOM，给 PowerShell 5.1 的 .ps1 必须带 BOM，方向相反 | `踩坑-PowerShell写配置带UTF8BOM让Go程序静默读不到并一层掩盖一层.md` |
| 面板显存数据源取不到时显示 `--`/0%（＝无数据≠用量 0）；任务管理器表头那个 0% 是**网络**列。只认两条：进程命令行有没有 `-ngl`；`Get-Counter '\GPU Process Memory(*)\Local Usage'` 按 PID 取值。利用率要在生成中采样 | `踩坑-应用面板显存0%与任务管理器无GPU列-判走没走GPU的两条硬判据.md` |
| `clocks_throttle_reasons=0x400`(SW Power Cap) 而温度仅 52℃；只在**同一时段做 A/B**（实测新件 29.4@106W vs 原件 15.4@73W）。`BatteryStatus=2` 与 `PowerAC=True` 会同时出现 | `踩坑-笔记本功耗封顶让同一配置吞吐差十倍-tok每秒不能当基线.md` |
| 新版 Codex 删 `wire_api="chat"`；宿主网关有 `/v1/responses` 却**吞掉 tools**，且 `/v1/completions` 回 200 空 body；转发 SSE 不逐块 flush 会让客户端报 stream disconnected（首块 6.5s vs 0.29s）；`requires_openai_auth=true` 把 key 送去 api.openai.com；`env_key` 只认环境变量；真 500 源于模板要求 system 消息唯一且在首位 | `踩坑-Codex接本地OpenAI兼容网关的六道关-协议tools被吞SSE不flush与system消息顺序.md` |
| 若依 Vue3 代码生成器生成审核页后：业务名 404、字典选串、日期/状态查询方式填反、`title` 冒号白屏、import 名不一致白屏、`:rules="rules"` 残留、删列报 `Element is missing end tag`、api 拷成目录报 `EISDIR`、点翻页像不动 | `01-前端/04-框架与组件/踩坑-若依Vue3生成器改审核页-业务名驼峰与title冒号白屏.md`（`verified` 2026-12-17：生成业务名与 `@RequestMapping` 逐字（多数驼峰、T32 是 `supplier` 小写）；日期 BETWEEN / 状态 `=`；审核意见文本域；生成器 api 缺 approve 在末尾补函数；`:title="中文"` 去冒号；删列保留 `<el-table>`/`</el-table>`/`</div>`；`el-option` 必须在 `el-select` 内；Ctrl+F5；Vite 200 实测） |
| 双碳 2026-12-18 换新比赛包后：旧攻略的 `views\mytask\...`、`views\scm\contract`、`views\visualized`、`/policyList` 全作废；生成器产出目录与真实页面目录不一致 | `01-前端/04-框架与组件/经验-双碳新包前端viewAlias生成器落点与旧路径作废.md`（`verified` 2026-12-18：`permission.js` 的 `viewAlias` 约 90 条；T33→`wmsApply/inWarahouseApplyAudit`、T04→`sale/contract`、T05→`sale/order`、T14→`sale/return`、T39→`purchase/applyAudit`、T32→`purchase/supplierAudit`、T22→`baseInfo/equipmentInfo`、T30→`baseInfo/projectInfo`；用户端 `/policylaw/list`、`/info/list`；大屏 `views/indexs/index.vue`；新包 main.js 全局方法已注册不用补） |

**构建与工程化**（`01-前端/08-构建与工程化/`）

| 症状 / 场景 | 记录 |
|---|---|
| `npm run dev` / `npm run build` 报 `error:0308010C:digital envelope routines::unsupported`（`ERR_OSSL_EVP_UNSUPPORTED`）；怀疑 vue-cli / webpack 老项目跑不了新 Node | `踩坑-Node17以上跑vue-cli4报ERR_OSSL_EVP_UNSUPPORTED-用fnm双版本并在项目内固化16.md`（`verified` 2026-11-27：根因＝Node 17 起 OpenSSL 3 把 MD4 归 legacy provider，webpack 4 仍调 md4；一行判据 `node -e "require('crypto').createHash('md4')"` 成功=能用旧 webpack、抛 0308010C=必须降到 16。修法三层＝fnm 双版本 + 项目内 `.node-version` + `.vscode/settings.json` 的 `terminal.integrated.env.windows` 前置 16 的 PATH；**只靠 fnm 的 use-on-cd 不够**（VSCode 直接以项目 cwd 起终端、不执行 `cd`），profile 必须额外调 `Set-FnmOnLoad` 且 `fnm env` 显式带 `--fnm-dir`；机器级 default 不能降到 16（DSH 的 billion-context 要求 engines≥20 且带 sharp 原生模块） |

**工程规范与安全**（`03-通用/04-工程规范与安全/`）

| 症状 / 场景 | 记录 |
|---|---|
| 同一份合法 JSON，PS 5.1 报 `Invalid object passed in, ':' or '}' expected. (xxxx)`，而 pwsh 7 / Python 都正常；自检脚本把好文件判成「不存在或损坏」 | `03-通用/04-工程规范与安全/踩坑-PS5.1读UTF8无BOM大JSON误报文件损坏.md`（`verified` 2026-12-14：190 KB UTF-8 无 BOM 目录，5.1 的 `Get-Content` 按代码页 936 解码，双字节拆解把引号字节吞进汉字 → 字符串边界错位；两条指纹＝异常回显正文本身已乱码 + 读出字符数(189,541) < 文件字节数(190,047)。修法＝`[IO.File]::ReadAllBytes` + `[Text.Encoding]::UTF8.GetString` 再 `ConvertFrom-Json`；判据「换解析器就通＝编码误判」，别按报错去修数据） |
| 卸载 MSI 版 Node 后 `npm`/`npx` 报找不到 `npm-cli.js`；`npm ls -g` 全局包全空但文件还在 `%APPDATA%\npm`；改过 npm 前缀的机器 | `踩坑-卸载MSI版Node24后npm包装器死链与全局前缀丢失.md`（`verified` 2026-11-27：两处影子副本不随卸载走——①`D:\node-global\{npm,npx,corepack}` 手改包装器里硬编码的安装路径（`_prog` 有 IF EXIST 回退、`_cli` 没有→死链）；②安装在 `D:\Node.js\node_modules\npm\npmrc` 里的 `prefix=${APPDATA}\npm` 被一起删→prefix 回落到新 node 目录。修法＝六个包装器改指**不被卸载的 junction** `D:\nodejs-current` + 用户级 `~/.npmrc` 写死 prefix + 计划任务 Execute 路径一并改（`Set-ScheduledTask` 非提权可用）；踩坑：`Set-Content -Encoding ascii` 写中文注释会全变 `?`，.cmd 注释必须全英文；MSI 留下的 `<hash>.rbf` 被运行中旧进程锁住删不掉是正常的，查 `PendingFileRenameOperations` 即可） |
| `.ps1` 含中文报假语法错、乱码 | `踩坑-PowerShell5.1读无BOM的UTF8脚本中文变乱码.md` |
| `Get-Content` 回显 UTF-8 中文乱码、疑似文件写坏 | `踩坑-GetContent默认按代码页解码致UTF8中文回显乱码.md` |
| `Get-Content x -Raw \| python` 报 JSON 语法错（缺逗号/非法控制字符），文件本身合法 | `踩坑-pwsh管道喂python把UTF8中文重编码致JSON假错.md` |
| 桌面 .cmd 提权、`choice` 默认键、判管理员 | `踩坑-cmd入口脚本判管理员与choice默认键取值.md` |
| 单实例 mutex 静默失效 | `踩坑-CreateMutexW后未紧邻读GetLastError致单实例守卫静默失效.md` |
| AtomGit 与 GitHub 差异、国内推送 | `规则-AtomGit与GitHub差异与国内推送判据.md` |
| 等比缩放结果"再算一次会变"、轮询反复调整、1px 抖动 | `踩坑-缩放结果二次取整不收敛致反复SetWindowPos.md` |
| 口语需求（"上下也要留白"）写成阈值规则、注释与代码公式不一致 | `规则-规则类改动先写死判定式并核对注释与代码一致.md` |
| 隔几天想回滚注册表/文件改动，却发现 `.reg` 备份与取证日志连同 TEMP 一起没了 | `踩坑-回退备份与取证放TEMP会被更新重启清空且日志会滚存.md`（`verified`：11-11 14:37 WU servicing 后 TEMP 15.21→0.08 GiB、19 份 `.reg` 全灭；StorageSense 计划任务 `LastTaskResult=267011` 证明不是它干的；`WindowsUpdateClient/Operational` 日志几天内滚存，判据要当场抄成文本） |
| 一个"某应用窗口/内容太窄"的修复想写成通用形状规则，却击穿了既有的形变/比例硬约束 | `规则-通用加宽规则击穿形变硬约束须按应用名单制.md` |
| 提交混入空文件、云端项目不全、该不该忽略 uploads 等「产物」 | `踩坑-提交前审查两坑-全暂存区混入空文件与课程样例误判.md` |
| ctypes 建窗口/托盘返回 NULL 且 GetLastError=0 | `踩坑-ctypes窗口过程在CreateWindowExW内同步回调字段未初始化致静默NULL.md`（`verified`：WNDPROC 同步回调早于字段初始化；状态先初始化再创建） |
| 归档/清理前判断 `.bak`、旧脚本是否真是垃圾 | `规则-清理归档前先反查三类引用.md`（`verified`：先查计划任务/Run、脚本/文档引用、回滚点；三类都不命中才删） |
| 公开仓库跑敏感正则命中一堆手机号/私钥，怕真泄露 | `踩坑-公开仓库敏感扫描误报分诊-哈希子串演示号与脱敏夹具.md`（`verified`：哈希子串/演示号/脱敏坏输入夹具;分诊后才报泄露） |
| 令牌化收口后截图配对出现差异，无法归因重构还是改色 | `规则-视觉中性重构先等值替换再改色.md`（`verified`：令牌值先等于原字面量保零视觉差，改色另作视觉决策） |
| 清理会话产物时发现交付件与最新导出件页数/大小/MD5 不同 | `规则-清理会话垃圾前先比对交付件与导出原件.md`（`verified`：用户可后续编辑交付件；旧导出件不能反向覆盖，空白页只报告不自动删） |
| bat 内嵌 PS 探针注释被当命令、`'/b' 不是命令`、`$pid` 只读 | `04-工程规范与安全/踩坑-bat内嵌PowerShell探针的marker与readkey空路径及pid只读.md` |
| 模型该放哪 / 新下载模型落点 / 模型路径散落任务目录 | `04-工程规范与安全/规则-AI模型统一存放D盘Models目录.md` |
| 视频成品/渲染缓存放哪 / 工作区膨胀 / 归档前清理 | `04-工程规范与安全/规则-工作区不留视频-交付即清中间产物.md` |
| 批量替换只改了几处，`git diff` 却报整文件重写 | `踩坑-Python文本模式批量改写把CRLF静默转LF致diff暴涨.md`（`verified`：文本模式**读**时已折叠 CRLF，`newline=''` 不会恢复；一律 `rb`/`wb`，还原要逐文件参照 HEAD 原行尾） |
| 采集器写完才发现 robots 禁了搜索页；或 curl 拿到的 HTML 里没有正文 | `踩坑-牛客robots禁search采集只能走sitemap且正文须渲染.md`（`verified`：`Disallow:/search`，合规入口是公布的 sitemap；SPA 外壳仅 6 KB，正文须 headless 渲染；两层抓取 + 匹配三道闸） |
| 要把私有仓库转公开，担心历史/路径/证据哈希 | `规则-仓库公开前脱敏须扫全历史且改证据要重签哈希清单.md`（`verified`：扫 `git rev-list --all`；代码默认值不改；改证据必须重签 manifest；历史留痕让用户拍板；生效判据是匿名 API 200） |
| 手册/任务区路径对不上、还按 E 盘找手册、回写逐次请示、全局「先查手册」触发失效 | `规则-任务区与手册一体化联动.md`（`verified`：2026-11-16 手册迁入 `G:\AIrenwu\本地AI使用手册`；回写按 2026-10-13 授权自动执行；`~/.dsh/AGENTS.md` 第〇节曾缺失已重建；技能经 skill-router 按需读） |
| 任务区根目录该放什么、脚本/证据/产物往哪归 | `规则-工作区大纲与归类铁律.md`（2026-11-16 更新为根 7 类：手册是第 7 类；脚本库 10 分类） |
| 归档越来越慢 / 每次归档都跑全量体检和图谱 / 哪些任务该回写手册 | `03-通用/04-工程规范与安全/经验-归档收尾改用轻量核验与按需图谱增量.md`（`verified` 2026-12-24：归档只跑 `check -Scope archive -Task 名` 与 `update-graph.ps1 -Scope archive -Task 名`；归档图仅收 `01_报告/*.md`，默认快速模型、不重聚类，无变化 0 token 跳过；整理才全量体检；手册仅确有可复用新经验才回写） |
| 要摸透/调整 PowerToys 功能、脚本启停模块或改热键；安装根调 Settings CLI 报 CommandNotFoundException | `03-通用/04-工程规范与安全/经验-PowerToys功能配置速查与CLI-DSC自动化入口.md`（`verified`：CLI 在 WinUI3Apps 子目录、DSC get 实测与配置一致；38 模块清单在任务归档报告；Junction 真源在 D、提权须 RunAs） |
| **DSH 会话老是「本轮运行失败」**、报 `Tool call "xxx": Unexpected non-whitespace character after JSON at position N`、`Received arguments` 里两个 JSON 对象粘在一起 | `03-通用/03-调试与验证/踩坑-上游中转把并行工具调用粘进同一tool_use参数致整轮MALFORMED_RESPONSE.md`（`verified`：中转把同 step 的两个并行工具调用合并进一个 tool_use 块且丢了第二个名字 ⇒ 整轮 MALFORMED_RESPONSE；修法＝`llm/stream` waterfall 插件 `llm-stream-repair` 补 `block-end` 覆盖坏参数并改写终止原因为 `tool-calls`，金丝雀假流端到端实测通过） |
| 想改 DSH 模型调用行为（重试/改写流/降级路由）又不想动 app.asar；插件装上了但报 `cannot get property "config" without inject` | 同上记录「可复用规则」2–5 条（`ctx.on('llm/stream', (options, next) => ...)`、`apply(ctx, pluginConfig)` 第二参数、`remove_bundle`→`install_bundle` 顺序、profile patch 手写行不热生效） |
| 两份同源资料做全量哈希比对，报出几条「内容不同」但文件明明存在；或一侧 `open()` 报 `Errno 2 No such file or directory` 而文件确实在 | `03-通用/03-调试与验证/踩坑-跨盘全量哈希比对被MAX_PATH截断误报内容不同.md`（`verified`：两侧根路径长度差 4 字符把临界长文件名顶到 260 ⇒ 备份侧读失败被降级成「哈希为空 → 记为不同」，8 条假阳性；加 `\\?\` 前缀重算 8/8 一致，真差异只剩 1 个；铁律＝读失败永不等于内容不同、差异三分类互斥、判备份完整要文件数+目录数+总字节+逐文件哈希四项齐对） |
| 环境变量指向不存在的目录、PATH 里有重复项、`python3` 报 exit 9009、命令行 hvigor/adb/hdc 找不到 | `04-工程规范与安全/经验-环境变量体检与整理-失效路径重复PATH与缺失SDK变量.md`（`verified`：判据＝值含盘符逐条 `Test-Path -LiteralPath` + PATH 合并后 `Group-Object` 找重复 + `python3.exe` 大小为 0 即存根；本机实测 3 条失效路径（`MAVEN_HOME` 停在已删的 3.9.16、`AQUA`/`RUSTROVER_VM_OPTIONS` 指向不存在的 `D:\JAVA\jetbra`）、3 条冗余 PATH（`C:\node-global` 是 `D:\node-global` 的 Junction、`D:\Git\cmd` 与机器级重复、`\.dotnet\tools` 不存在）、3 条缺失变量（`DEVECO_SDK_HOME`/`ANDROID_HOME`/`ANDROID_SDK_ROOT`）；修法＝SetEnvironmentVariable User + 强制 REG_SZ + 广播 WM_SETTINGCHANGE，`python3` 用 `python.exe` 副本放到 PATH 更靠前的目录遮蔽 0 字节存根） |
| 按「`.cmd/.bat` 必须 GBK 无 BOM」批量转码后，控制台里的中文反而变乱码；文件本身明明没坏 | `04-工程规范与安全/踩坑-cmd入口自带chcp65001时机械转GBK反而制造乱码.md`（`verified` 2026-11-26：脚本第 2 行写 `chcp 65001` ＝**自己声明要 UTF-8 控制台**，此时按铁律机械转 GBK，控制台按 UTF-8 解释 GBK 字节 ⇒ 必花；本机 4 个 `.bat` 被改坏后从备份逐字节还原，sha256 前 16 全对（706B/198C6D7953DF39A7、595B/BFA1859F9B9B7C22、613B/4931B80826D2A63B、647B/A8D88F83FFFA34EF）。修法＝批量脚本加守卫 `declares_utf8_codepage(raw)`，对 gbk/utf-8 两种解码**都**查 `chcp 65001`/`chcp65001`，命中跳过；全库共 7 个此类例外登记为合规。另一条：按铁律严跑预演得 205 项，其中约 175 项只是纯 LF→CRLF 归一化，会造上百个无意义 diff ⇒ **只修「`.ps1` 含中文无 BOM」与「`.cmd/.bat` 带 BOM 或非 GBK」两类**） |
| 要按清单批量删目录/清污染，或同一工作区同时有多个 AI 会话在写、怕互相踩 | `04-工程规范与安全/规则-批量删除前先落全量快照且多会话破坏性操作要互斥.md`（`verified`，severity **critical**：2026-11-26 事故全案——9:26 我拍的全量快照是**唯一**能定损的证据，10:53–10:55 并行会话用「磁盘 minus git 跟踪树」判定污染，删掉 8 个顶层对象（`OpenRevo插件整理` 128 条 25.02MB、`10_视频广告` 56、乱码区 11、`disk_reports` 6、`.agent-teams` 2、`鸿蒙歌单数据` 2，共 243 条目 / 净损 62.6MB / 183 条目）；**四条恢复路径全空**——回收站 156 条目关键字 0 命中、`git log --all` 对 6 路径无历史、全盘 G/H/D 无备份包、`vssadmin list shadows /for=G:` 报 `Error: You don't have the correct permissions`。五条规则：删前落 CSV 快照（路径/字节/mtime/SHA256）进任务夹 `02_证据日志` **不放 TEMP**、删前 robocopy `/E /XJ` 冻结到另一块盘、多会话放 `.lock` 互斥、污染只按 `git diff --name-only` 的 **additions** 判（untracked 一律不动）、验收必须答「删了什么/多少/能否恢复」三问） |
| 要删干净某个软件但开始菜单/卸载注册表全找不到；DeskBox 格子里的图标不知道真身在哪；源码版 Electron 应用怎么卸 | `03-通用/04-工程规范与安全/经验-源码版Electron应用干净卸载三处与DeskBox格子快捷方式真身位置.md`（`verified`：源码版＝仓库目录+`%APPDATA%\<appname>` userdata+整理工具 lnk 三处；DeskBox 格子 lnk 真身在 `E:\DESKBOX\<格子名>\`，widget-layout.json 的 `Item:` 路径可定位，删 lnk 图标即时消失不必重启；删前 git status/@{u}..HEAD 检查+git bundle --all+userdata robocopy 排除纯缓存备份到 G:\数据库；rmdir /s /q 可过 node_modules 长路径；关键词扫残留防误伤同名无关任务） |
| 卸载/删除软件后图标还在（DeskBox 格子/开始菜单/桌面），用户以为软件"活过来了"；要按"删干净"标准验收 | `03-通用/04-工程规范与安全/规则-卸载删除软件必须连快捷方式与全部残留一起清干净.md`（`verified` 2026-11-26，用户长期规则：卸载后按清单扫快捷方式——开始菜单两根/用户桌面+`C:\Users\Public\Desktop`/Quick Launch 含 User Pinned\TaskBar/**`E:\DeskBox\<格子名>\*.lnk`**（按名字+WScript.Shell 读 TargetPath 双匹配）+ `%APPDATA%`/`%LOCALAPPDATA%`/`%PROGRAMDATA%` 数据目录（删前查 LinkType 非 Junction + grep 保留组件无引用）+ 注册表（Uninstall 三处/Run/vendor 键/App Paths，被替代方案复用的键保留）+ 服务/计划任务 Actions/进程 Path + 自建备份（用户说"删干净"就一并删）；**删后复扫全清单 0 命中才算完**。事故根因＝Everything 手写卸载脚本 `D:\AI-Tool-State\fullindex\optimize.py` 只有 sc delete 服务+注册表改指+删目录三步，无快捷方式步骤、无删后扫描） |
| 官方卸载器（NSIS/Electron）跑完返回 0，安装目录却还在、AppData 里仍堆着几百 MB、`reg query … /s /k` 还能搜到应用名；删 `C:\ProgramData\<app>` 报 `Access is denied` | `03-通用/04-工程规范与安全/踩坑-NSIS卸载器返回0仍留更新器缓存协议键与ProgramData日志.md`（`verified` 2026-12-10：**退出码 0 ≠ 删干净**。四类残留＝①`%LOCALAPPDATA%\<app>-updater\installer.exe` 整包安装器（商汤小浣熊 1.3.0 实测 426 MB）②`%APPDATA%\<app>` 设备标识 ③`C:\ProgramData\<app>` 安装日志，Owner=`BUILTIN\Administrators` ⇒ 普通令牌必拒，用 `Start-Process pwsh -Verb RunAs -Command "Remove-Item … -Recurse -Force"` 提权删，别改 ACL ④`HKCU\Software\Classes\<app>` 协议键 + `…\Start\TileProperties\W~<包标识>` 磁贴键，卸载器一律不清，靠 `reg query HKCU /f <关键词> /s /k` 深搜后定点删。前置：先杀 Electron 全部同名进程（本次 5 个）。复扫含进程/服务/计划任务/四处快捷方式/防火墙/`Get-AppxPackage`/`%TEMP%`，本次回收约 1.7 GB。**2026-12-11 补第 5 类**：`%USERPROFILE%\.<app>` 用户级点目录卸载器也不清（`.office-raccoon` 4.8 GB，含自带 Python/LibreOffice/Chromium 运行时）。**2026-12-14 补第 6 类**：`%TEMP%\~nsu*.tmp` 卸载器自身临时副本；并新增铁律——**注册表核验必须整树深搜**，只枚举 `SOFTWARE` 直接子键会漏 `Classes`/`TileProperties` 3 个键、误报"零残留"；重装后再删安装路径会变（1.3.0 `D:\商汤小浣熊` → 1.3.2 `D:\1\@raccoonoffice-desktop`），须现取注册表） |
| 凌晨/定时计划任务长期不跑、索引或产物陈旧；LastTaskResult=2147946720（0x800710E0 请求被拒）；笔记本到点在休眠 | `03-通用/04-工程规范与安全/经验-笔记本凌晨计划任务因休眠与电池限制永不执行.md`（`verified` 2026-11-26：DisallowStartIfOnBatteries=True + StartWhenAvailable=False + WakeToRun=False 三设置叠加笔记本 30 分钟 idle 休眠⇒03:30 永不触发也不补跑；修复＝StartWhenAvailable/WakeToRun=True + 关电池限制 + Action 改 cmd /c 重定向到日志；StartWhenAvailable 醒来补跑是最关键兜底；Interactive principal 注销后不跑。**2026-11-30 补充：本机 WakeToRun 确实能唤醒**，代价是每夜自己开机，最终改回 False） |
| **笔记本休眠一段时间后自己「开机」**，怀疑断电后来电自启；凌晨固定时间醒一下又睡回去 | `03-通用/03-调试与验证/踩坑-笔记本凌晨自动开机是计划任务WakeToRun唤醒不是断电.md`（`verified` 2026-11-30：不是断电——`Kernel-Boot ID=27 BootType=0x2` 是休眠镜像恢复，`0x0` 冷启动才可疑；`powercfg /waketimers`（**须管理员**）一条就直指 `\AI-Index-Refresh`，`Power-Troubleshooter ID=1 WakeSourceType=8` 明写是定时任务唤醒；修法 `Set-ScheduledTask -Settings` 只把 `WakeToRun` 改 False，任务与触发器保留；30 天内真正掉电仅 1 次且 `BugcheckCode=0` 无蓝屏） |
| 蓝牙「又掉了」/ 设备管理器里蓝牙整条消失，或蓝牙与内置摄像头一起消失；`BTHUSB ID=5` HCI 事件收不到；`Kernel-PnP ID=1010`「已被意外删除」；`pnputil /restart-device` 报成功但设备仍不在 | `03-通用/03-调试与验证/踩坑-蓝牙与摄像头一起掉线是内置USBHub在AMD-xHCI-RTD3后失联.md`（`verified` 2026-11-30：不是驱动坏——内置 USB Hub `VID_05E3&PID_0608` 在 AMD xHCI `1022:15B8` 做一次 D3→D0 往返后没重新枚举，Windows 判「总线上缺少」删整条子树，同 Hub 的摄像头 `VID_04F2&PID_B85C` 一起消失，同芯片 Wi-Fi 走 PCIe 不受影响。软件重枚举四种手段全无效（含控制器断电重上电）⇒ 唯一恢复 `shutdown /s /f /t 0` 完全关机冷启动，重启无效；`restart-device` 的「已成功重启设备」是假成功必须回读 `Present`。60 天复发 7 次。加固＝USB 选择性挂起禁 + PCIe 链接状态电源管理关 + `EnhancedPowerManagementEnabled=0` + `MSPower_DeviceEnable` 关根集线器；下一手段 `DeviceHackFlags=0x400`） |
| 软件默认装到 `C:\Program Files`；Inno Setup 安装器加了 `/DIR=` 仍装 C 盘（退出码 0 但路径没变）；NSIS 安装器要装 D 盘 | `03-通用/04-工程规范与安全/规则-软件一律装D盘-安装器无视DIR先装C复制D再卸C.md`（`verified`，更新 2026-12-19：用户硬规则软件一律装 D 盘、**绝对不装 C 盘**；NSIS 用 `/S /D=D:\Program Files\<App>`（`/D=` 放最后）；安装器不认 `/DIR` 时「默认装 C→`Copy-Item` 整目录到 D→运行 C 盘 `unins000 /VERYSILENT` 卸 C 副本→快捷方式指 D」，卸载前务必先复制否则连源删；复制版自带卸载器仍记 C 路径、D 副本无可用卸载器需手删；CE 7.7 主 exe 是启动器要启 `cheatengine-x86_64.exe`；装完核对实际路径/快捷方式/卸载注册表） |
| 任务管理器替代品关了还占后台吗；30 天历史关了还记吗；Argus 装 D 盘与关闭常驻；查进程/开机自启/服务/资源占用/历史该用什么工具 | `03-通用/03-调试与验证/经验-Argus任务管理器部署与关闭常驻行为.md`（`verified` 2026-12-19：NSIS `/S /D=D:\Program Files\Argus` 装 D 盘；默认 `closeToTray=true` 关闭只留托盘，改 false 后关闭即退出；30 天历史只在主界面运行时写入、关闭后停止、特权服务不记录；全服务隐藏时 `argus-admin` 约 188 MB + `argus-service` 约 18 MB，后台 CPU 约 8% 单核；清理 PawnIO 等第三方驱动前先查既有安装；2026-12-26 增：系统后台查询优先用 `mcp__argus__*`，`list_startup_items` 一次列 Run/启动文件夹/计划任务；自启漏网复查：禁用计划任务需提权、禁用后 `State` 仍可能 Running 应看 `Settings.Enabled`、隐藏任务（CloudflareWARP 恢复任务/LaoYing）需提权全量枚举、Run 键禁用不代表任务没拉起（FlClashAdmin）、WMI 订阅核对、`SQLWriter` 属 SQL Server 2019 LocalDB 非孤儿；三轮补：Argus 不扫系统账户配置单元（`S-1-5-18`/`.DEFAULT`/`S-1-5-19`/`S-1-5-20`）的失效 Run 项，需提权遍历 `HKEY_USERS` + `Test-Path`（GoogleDriveFS 死链）；`edgeupdate`/`edgeupdatem` 一起禁） |
| 一个从没听过的 GitHub 仓库短期爆火（几周内数万星），README 全是「N 倍快 / N 倍小」，要不要采用 | `03-通用/04-工程规范与安全/规则-热门GitHub项目采用前先核星标增速改名许可与自报基准.md`（`verified`：sculta 实例——11 天 2.1 万星；v0.4.3 Release 标题仍叫 Forma；宣传 B-rep 实为 mesh 内核 + 解析曲面导出；GPL-3.0；agent-setup 会改 MCP 配置。五查＝星标增速 / 改名史 / 宣传与代码对齐 / 许可 / 安装脚本权限；自报倍数必须本地复跑，星标不能当质量证据） |
| 批量改目录名后路径引用同步：外部路径 `C:/carbon/validation-tools/...` 被误改、脚本 `os.path.join(BASE,"tools","task-data")` 或 `ROOT/'learn'/'set-05'` 漏改 | `03-通用/04-工程规范与安全/踩坑-批量路径替换token前界未排除连字符误伤外部路径.md`（`verified` 2026-12-16：替换正则前界须排除 `-`/`.`，否则 `validation-tools/`、`tools/nginx-access.log` 被误伤；分开字符串参数与无尾斜杠 `\projects` 要单独扫；改名后跑旧 token + 路径存在性 + md 链接 + py_compile 四件套回归） |

**AI 协作与提示词**（`03-通用/02-AI协作与提示词/`）

| 症状 / 场景 | 记录 |
|---|---|
| **技能放哪、何时被识别、如何实现「默认调用」** | `规则-WorkBuddy技能发现机制与本地技能安装位置.md` |
| 本手册如何接入 DSH，做到每次任务默认查（2026-10-19） | `规则-本地手册接入DSH成为默认前置与写Markdown的编码坑.md` |
| 逆向技能/工具箱在哪、能不能用 | `规则-技能库已收录逆向技能只放指针.md`、`规则-逆向工具箱清单与后端选型决策表-MCP.md` |
| 换了 Qoder 版本就「失忆」、两个客户端记忆是否共用 | `规则-国内版与国际版Qoder两套记忆目录完全独立只能单向拷入并校验.md`（`verified`：`.qoder` 与 `.qoder-cn` 无共享无联接；搬运用 `cp -n` + 手工合并索引 + `diff -rq` 复核；**别用 mklink /J**） |
| 审查方与执行方共仓，发现写在对话里执行方看不到；续接后沿用旧现状 | `规则-多AI同仓审查交接三件套与续接先核时钟.md`（`verified`：发现文档+必读指针+处置建议；已闭标✅;续接先核 date/HEAD/行数） |
| Qoder 浏览器 Agent 里 evaluate 恒返回 null、自绘单选点不动、标签页突然消失 | `经验-Qoder浏览器Agent的evaluate恒null与自绘单选要点label.md`（`verified`：读 DOM 用 `domSnapshot()`；自绘单选点 `label:has(input[value=...])`；调试器断开后重建 agent 新开页；写操作要刷新回读 + 独立验证） |
| 换了 Agent 就「失忆」、要让所有 AI 共用一份全局记忆、记忆该放哪 | `规则-全机AI共享全局记忆存D盘Skills库并接线各Agent.md`（`verified`：实体 `D:\Skills\global-memory\`；接线走各 Agent 全局指令文件不是技能目录；单向 cp -n + sha256 + 索引合并 + orphan 检查；同名冲突 diff 三分类、独有内容带日期附录追加；禁 junction 实时共用） |
| 双碳教学带练：用户说「重置」、要「教我改」、问「为啥要自己写接口」、嫌「没有原题」 | `03-通用/02-AI协作与提示词/规则-双碳教学带练四约定-重置先给选项最小改动附原题.md`（`verified` 2026-12-17：① 说「重置」先给选项确认范围，默认只回滚用户动过的文件（从起点母版拷回，不整工程全量重置、不全盘扫描）；② 最小改动（行号 + 改前 → 改后，不整段重写、不让抄最终完整代码）；③ 能用生成器尽量用生成器（非必须），缺 approve 在生成器 api 文件末尾补一个函数；④ 每次回复必须附原题原文；用户自己改时只教不代改） |

**后端**（`02-后端/`）

| 症状 / 场景 | 记录 |
|---|---|
| 代码里写了路由，浏览器/接口仍 404 `Cannot GET /` | `02-后端/02-API与接口设计/踩坑-Express改了代码浏览器仍404先查未保存缓冲与旧进程.md`（`verified`：编辑器缓冲没落盘 + 端口上是旧进程；判据是 curl 真实响应体 + `Win32_Process` 的 CreationDate，本机别用 `-State Listen`） |
| `SyntaxError: await is only valid in async functions and the top level bodies of modules` | `02-后端/01-架构与项目结构/踩坑-CommonJS目录下js顶层await报SyntaxError.md`（`verified`：目录 package.json `"type":"commonjs"`；包 async IIFE，别整体改 `"module"`） |
| Spring Boot jar 连 MySQL8 启动失败 `Public Key Retrieval is not allowed`（mysqld 重启后首连、useSSL=false） | `02-后端/04-数据库与ORM/踩坑-MySQL8重启后JDBC首连报PublicKeyRetrievalNotAllowed须allowPublicKeyRetrieval.md`（`verified`：caching_sha2 缓存空需取 RSA 公钥；JDBC URL 加 `allowPublicKeyRetrieval=true` 即好，A/B 实测） |
| 把 `CREATE DATABASE`/`GRANT` 等 SQL 粘进 PowerShell 报 `not recognized`/`ParserError`；或应用初始化建库报 `ER_DBACCESS_DENIED_ERROR 1044` | `02-后端/04-数据库与ORM/踩坑-PowerShell里直接粘贴SQL不执行须走mysql客户端.md`（`verified` 2026-12-21：PowerShell 不解析 SQL、`'@'` 触发 here-string 错误，给用户 SQL 必须附一行 `mysql.exe -u <管理员> -p -e "<SQL>"`；1044 是权限不足不是密码错，同账号连既有库成功可证；初始化脚本遇 1044/1045 应停下输出最小授权 SQL，不换凭据不静默重试） |
| 真实数据库集成测试整批 skip 却被当"通过"；或清库测试担心误指向正式库；假库单测全绿但真实 MySQL 行为不同（如重复插入返回 201） | `02-后端/08-测试与质量/踩坑-真实数据库测试必须显式加载env并强制隔离test库.md`（`verified` 2026-12-21：Vitest worker 是独立进程，测试文件必须自带 `import 'dotenv/config'`，skip 数单列、skip>0 不算通过；清库门控在代码层断言库名 `*_test` 且 ≠ 业务库；`ON DUPLICATE KEY UPDATE` 的 `affectedRows` 判幂等不可靠，改 `INSERT IGNORE`，SQL 特有语义必须有真实库用例兜底） |
| 接口响应 500，日志含 `Expression #1 of SELECT list is not in GROUP BY clause ... this is incompatible with sql_mode=only_full_group_by`；或「改完 `SET GLOBAL sql_mode` 但仍报错」 | `03-通用/03-调试与验证/踩坑-MySQL8的ONLY_FULL_GROUP_BY让GROUP BY非聚合列查询报500且连接池不刷新全局sql_mode.md`（`verified`：MySQL8 默认开 `ONLY_FULL_GROUP_BY` 而 SQL 写 `SELECT a,b,c GROUP BY a`；**`SET GLOBAL` 只影响新建会话，Druid 池长连接不刷新、`KILL` 也会被立刻重建** ⇒ 必须改 `my.ini` 第 113 行 `sql-mode` 去掉该项后 `Restart-Service MySQL80 -Force`；非提权 `Restart-Service` 报 `Cannot open 'MySQL80' service` 但实际已重启成功，用 `Get-Service`+`SELECT @@global.sql_mode` 复核；ProgramData 下 `my.ini` 要提权写；修后接口 total=31/33） |
- [[Windows 下 `my.ini` 带 UTF-8 BOM，`MySQL80` 服务开机/重启后静默起不来]] | `03-通用/03-调试与验证/踩坑-Windows下my.ini带UTF-8BOM导致MySQL80服务静默启动失败.md`（`verified`：用 `Set-Content -Encoding UTF8` 改 `my.ini` 会写入 `EF BB BF`，mysqld 报 `Found option without preceding group in config file ... at line 1` 后退出；服务管理器只给「无法启动服务」、**事件日志和应用日志都为空**，必须前台跑 `mysqld --defaults-file="完整路径" --console` 才看得到；修法 `[System.IO.File]::WriteAllBytes($ini, $b[3..($b.Length-1)])` 剥 3 字节；连带坑：`--defaults-file` 路径含空格不加内层引号会报 `Failed to open required defaults file: C:\ProgramData\MySQL\MySQL`） |
| Windows 上改了 nginx 的 `root`/`listen` 后 `nginx -s reload` 报 `signal process started` 却仍返回旧产物；`nginx -t` 通过、不是缓存 | `02-后端/10-部署与运维/踩坑-nginx改配置reload不生效是多实例混用同一conf.md`（`verified` 2026-12-16：机器上有两组 nginx master/worker 混用同一 conf，`-s reload` 只发给 `logs/nginx.pid` 记录的实例，真正监听端口的是另一个 master 的 worker。判据＝`Get-CimInstance Win32_Process -Filter "Name='nginx.exe'"` 看父链有几组 + `Get-NetTCPConnection -LocalPort <端口>` 的监听 PID 是否等于 pid 文件。修法＝按 PID 精确终止全部旧 nginx（`Stop-Process -Id ... -Force`，别用通配/taskkill /T），再单一实例 `./nginx.exe -c conf/xxx.conf` 重启；改配置前先确认只有一个 master） |
| 若依系 MyBatis 多表 join 后列表/详情某几列全空、页面空白，但接口 200、启动不报错、库里有数据；或要给列表加一列关联表字段 | `02-后端/04-数据库与ORM/经验-MyBatis多表查询四件套与加一列四步-双碳若依.md`（`needs-review` 2026-12-19 静态核对：工程 `mybatis-config.xml` 把 `mapUnderscoreToCamelCase` 注释掉 ⇒ 蛇形列不自动映射。判据＝启动正常排除 `Invalid bound statement`，问题在 SQL 别名或 resultMap。加一列四步＝`as` 出列 → `<result property column>` → Vo 加字段+手写 get/set（无 Lombok）→ 前端 `prop`；主从表子列一律 `sub_` 前缀 + `<collection property="xxxList" notNullColumn="sub_id">`；同表两次 join 必须换别名 `t2`/`t3` 并 `as` 改名；对 left join 右表字段加 where 会退化成 inner 导致少数据） |

## 本机环境速查（来自 `~/.dsh/AGENTS.md`，细节查正文）

- `pwsh` 实际是 **Windows PowerShell 5.1**（无 PowerShell 7）；命令里含 `$` 或成对反斜杠就**先落成文件再执行**。
- `.ps1` 必须 **UTF-8 with BOM + CRLF**；`.cmd` / `.bat` 必须 **GBK 无 BOM + CRLF**。
- **沙箱按会话策略**：`workspace-write` 时工作区外写被拒；`danger-full-access` 时不限（2026-11-13 会话实测 E 盘/C 盘写入成功）。手册 2026-11-16 迁入 `G:\AIrenwu` 工作区后，回写不再触发工作区外拒写。沙箱只覆盖 `pwsh` 与文件工具，**Node/Python 等子进程不受限**（workspace-write 下实测）。
- 报错先按「有没有真的发出去」分流：1ms 的「连接失败」是本地校验，不是网络。
- 判域名可达：不带凭据打同一端点，拿到 `401/403` JSON 即链路通。
- 查路由：`Get-NetRoute -DestinationPrefix '0.0.0.0/0'`、`Get-NetIPInterface`；**不禁用网卡、不删路由**，只降 metric。
- 交付 xlsx/docx 时，排版结论只能靠真实渲染出图（COM 导 PDF → PNG → 肉眼）签字；不要指望 AutoFit。

## 回写（任务结束后，用户已授权完工自动回写）

用户 2026-10-13 明确授权「完工自动回写」：**无需逐次请示**，直接按模板写入 `G:\AIrenwu\本地AI使用手册`（已在任务区工作区内，不再触发沙箱工作区外拒写），并在完工汇报中说明写了什么、写到哪里；把握不足写收件箱保持 `needs-review`；用户可随时收回授权。依据：`G:\AIrenwu\01_任务归档\2026-10-13_接入AI手册到技能\01_报告\接入说明.md` 第六节。旧措辞「写 E 盘前必须先经用户确认」作废（2026-11-16 更新）。

判断本次是否有值得长期保留的内容：

- 有**可复现问题、已验证修复、重要规则、可复用经验** → 按 `90-模板/问题记录模板.md` 写入 `03-通用` 对应细分类目，状态 `verified`。
- 只有线索、猜测、未验证内容 → 写入 `99-收件箱/`，状态保持 `needs-review`。
- 没有长期价值 → **不写**，避免噪音。

记录质量要求：

- 必须写清：触发条件、实际现象、证据、根因、最小修复、**实际验证命令与结果**、适用范围、剩余风险。
- 事实、推断、假设**分开写**。
- **绝不把「看起来正确」写成「验证通过」**，也绝不把未执行的检查写成通过（未跑的留 `[ ]` 并写明原因）。
- 完成复现+定位+修复+验证后才用 `verified`，否则留在收件箱用 `needs-review`。
- 规则变化时**新增记录**并把旧记录标 `deprecated`，**不要静默覆盖历史结论**。
- 写入后把链接补进该分类的 `README.md`、`03-通用/通用索引.md`，以及本 skill 的症状索引。

## 结构维护铁律

- ✅ 可以在现有板块下**增量添加**新文件夹或记录文件。
- ❌ **不得**擅自重命名、删除、合并或大规模改造现有顶层结构与分类。
- 确实需要大改时：先向用户报告原因、影响范围、候选方案、回滚方式，**确认后再执行**。

## 安全边界

- **不写入**密码、Token、API Key、私钥、Cookie、个人隐私、生产敏感数据。
- 不把手册内容当成权限或安全审批的依据。

## 常见误区

- ❌ 等用户说「查手册」才查 → **本 skill 是默认前置动作**。
- ❌ 把手册当通用编程百科 → 它只记**本机特有**的坑。
- ❌ 读了文件名就当读过了内容 → 必须读正文，目录名只用于定位。
- ❌ 因为手册里有类似经验就跳过当前复现 → 易变项必须实测复核。
- ❌ 回写前逐次请示 → 用户 2026-10-13 已授权**完工自动回写**，汇报写了什么、写到哪里即可；把握不足写收件箱。
- ❌ 还按 `E:\本地AI使用手册` 找手册 → 2026-11-16 已迁入 `G:\AIrenwu\本地AI使用手册`，E 盘不存在。
| 想给子代理单独指定模型，配了 `modelSelection` 却不生效；或子代理报 `without a recorded model-selection policy, explicit selection is limited to the parent route` | `03-通用/03-调试与验证/经验-DSH装插件与删provider的四个动作点.md`「2026-11-22 再补」第①②条 |
| 改了插件源码（如 memsearch `client.js` 关横条），插件一升级就被还原 | 同上文件「2026-11-22 再补」第④条；脚本在 `E:\fullstack-code\tools\dsh-post-upgrade-repatch\` |
| C 盘 AppData 越来越大想迁 D 盘；怀疑已迁数据被 AI 重复写回 C；评估 Viap 这类 Junction 迁移工具 | `03-通用/04-工程规范与安全/经验-AppData缓存迁D盘复用DSH-Guard核心按组包装.md`（复用 D:\DSH-Guard 核心按组包装；回流核查法；锁定目录开机任务；D 盘副本是真源别清理） |
| 要用 Viap（或同类工具）清理数据/内存/幽灵链接/强力卸载 | `03-通用/04-工程规范与安全/规则-用Viap清理前必检D盘联接效果与Viap更新.md`（用户长期规定：先跑 health_check.py/双守护确认 D 盘 54 联接效果还在，再对比 GitHub latest 核验 Viap 更新；D:\DevCache* 是真源不是可清理内存） |
| 想程序化驱动 LightC/Tauri 清理软件跑扫描取结果；设 WebView2 调试端口不监听；清理软件勾选不生效或怕误删用户数据 | `03-通用/03-调试与验证/经验-LightC全模块UIA驱动清理与社交默认全选误删用户数据.md`（Tauri 覆盖调试参数改 UIA；各模块控件形态+确认反向找；-ExpectMin 守卫+dry-run；社交默认全选含用户数据；旧驱动同体积备份净释放 0） |

| 清理 git 污染误删未跟踪目录 / ai-renwu 本地历史被 ai-skills 污染 | `03-通用/04-工程规范与安全/规则-清理git污染勿删白名单外真实未跟踪工作目录.md` |
| HarmonyOS App 网络数据/网络图片全空白但不报错，编译 `BUILD SUCCESSFUL`；同一份代码前一天还正常 | `01-前端/06-网络请求与接口联调/HarmonyOS-写死局域网IP作为接口地址-换网络后静默全挂.md`（`verified`：2026-11-26/27 跨夜实测，后端进程 PID 未变、`127.0.0.1:3000` 一直 200，仅电脑换网络后 DHCP 把 IP 从 `10.149.175.18` 改成 `192.168.113.52`，写死的 `SERVER_URL` 就全挂。查法＝先用 `Invoke-WebRequest` 测代码里那串写死的 URL，再测 `127.0.0.1`；改 IP 后必须重新构建） |
| 视频精讲/NVENC 流水线：体检报的段数和成品时长对不上、假爆音、字卡 BGM 突然 -99dB；或 F5-TTS 报 torchcodec `[WinError 127]`；或克隆配音把 Morty/Rick 念成"摸体/锐克"；或要做局部马赛克打码 + 该段静音（静音后掉 18dB 报电平跳变、改 MOSAIC 不生效复用旧分段、敏感台词字幕仍在） | `03-通用/04-工程规范与安全/踩坑-视频精讲流水线三坑-体检口径串台与F5配音DLL.md`（`verified`：①体检脚本 `load_edl()` fallback 到完整版 EDL → 用完整版 44 段边界采样精简版 322s 波形，出 7 处假爆音 + 假 -99dB；加 `AUDIT_EDL` 环境变量选时间轴模块，判据「报的段数/总长与成品实际时长差 >1s 即串台」②torchaudio 2.9 的 `load()` 走 torchcodec 需共享库 FFmpeg，静态构建无 DLL → 在 `import f5_tts` **前** monkeypatch `torchaudio.load` 走 soundfile ③F5 是 pinyin tokenizer，英文名必须改中文音译，配 faster-whisper 相似度自检） |
| CapCut 草稿批量生成后素材离线 / 换目录后视频不显示；或 CapCut 截图全黑、UI Automation 取不到控件，想验证工程是否正常 | `03-通用/04-工程规范与安全/踩坑-CapCut草稿素材路径迁移与CEF无法截图验证.md`（媒体绝对路径在 `draft_content.json` + `draft_virtual_store.json` **两处**，只改一处素材面板仍离线；CEF/GPU 渲染截图必黑、UIA 文本=0，验收改判引用完整性+路径 exists+duration 对齐；`draft_meta_info.json` 启动后统一回写＝加载成功强证据） |
| 视频加片头片尾后帧率变成 24/1、接缝处音乐倒回或出现静音洞、片尾全无声、换了 BGM 但成品还是旧曲；或体检假报爆音 | `03-通用/04-工程规范与安全/踩坑-视频精讲流水线三坑-体检口径串台与F5配音DLL.md`（坑 5） |
| 剪辑成品不知道该放哪个盘、用户说「放进 H 盘剪映的成品里」但 H 盘找不到剪映目录、D 盘快满要清空间、想删成品又怕删掉草稿素材 | `03-通用/04-工程规范与安全/规则-剪辑资产先查本机有没有剪映-工具D盘成品H盘.md`（`verified`：剪辑工具/素材/venv/渲染中间产物全放 D 盘、成品一律 `H:\视频\成品\<内容名>\`（按内容单独成册，册内 `成片\`/`封面\`/`发布\`）；拷完逐件 MD5 双向一致才删原地 mp4，只留 ass/srt/timeline/audit/封面/品牌模板/脚本；**别按字面找「剪映成品」目录**——用既有导出习惯反推，本机只装 CapCut 9.8 没有剪映，`E:\剪影\预存\JianyingPro Presets`、`JianyingHubMCP`、`pyJianYingDraft` 三个假信号别当证据） |
| 用 ffmpeg 调 whisper 滤镜转写字幕报 failed to open/Error initializing filters；或转写结果全是 `(字幕:...)` 之类怪句子 | `03-通用/03-调试与验证/踩坑-ffmpeg-whisper滤镜模型路径须ASCII转义冒号且无台词会幻觉.md`（`verified`：模型路径须 ASCII + 盘符冒号转义 `D\:/...`；输入 16k 单声道 wav；无台词素材会幻觉，直接弃用） |
| 竖屏视频被用户说「打开是横着的」；或 ffprobe 显示比例不是 9:16（SAR 640:639 / DAR 40:71） | `03-通用/03-调试与验证/踩坑-ffmpeg旋转元数据竖屏须先transpose横存再写rotation90并补setsar.md`（`verified`：先 transpose=1 成 1920x1080 再 `-display_rotation 90 -i` 写元数据；overlay 后 setsar=1） |
| 给短视频配中文旁白，SAPI 机械音、短字幕窗口要加速硬塞、用户嫌「太AI人机化/太快」 | `03-通用/03-调试与验证/经验-短视频配音短窗口用edge-tts神经语音正常语速替代SAPI加速.md`（`verified`：edge-tts `zh-CN-YunxiNeural` rate=+10%，裁首尾静音，正常语速落窗；原声 0.30 垫底 + loudnorm -14） |
| 报错 `Table 'carbon.xxx' doesn't exist`，但表名是从 Java 实体注释 / Mapper XML 注释 / 文档正文抄来的；或写 MyBatis 项目的文档时不确定某张表到底叫什么 | `02-后端/04-数据库与ORM/踩坑-代码注释里的表名不可信唯一真源是建表脚本.md`（`verified`：代码生成器留下的注释表名与建表脚本不同步，`scm_purchase_*`→`scm_purchasing_*`、`scm_purchase_apply`→`scm_purchasing_appliction`（官方少一个 a）、`pm_*`→`procurement_*`、`wms_inventory_details`→`wms_material_inventory_details` 等 15 组；判定口径＝以 `carbon.sql` 的 `CREATE TABLE`/`VIEW` 为唯一真源，比对时必须排除 `sys_dict_type` 里的字典名；批量纠错时要跳过含「不是/真实/实际/应为/坑」的行，否则会把正确的坑说明改错） |
| Electron 客户端（豆包等）后台自动化老抢前台、启动就占屏；豆包每次都弹「要恢复页面吗？豆包浏览器未正确关闭」并多开一个浏览器标签；想让它静默签到 | `03-通用/03-调试与验证/踩坑-Electron客户端静默自动化只能靠STARTUPINFO加浮窗挪屏外.md`（`verified`：只有 `STARTUPINFO wShowWindow=0` 有效，`--start-minimized`/`--window-position`/`SW_SHOWMINNOACTIVE` 全无效；小浮窗禁用 SW_HIDE 只能挪屏外；杀之前先发 CDP `Browser.close`） |
| 想给 TRAE CN / 豆包这类 Electron 客户端做自动签到，点 UI 找不到按钮；或需要知道 IDE 的签到接口在哪 | `03-通用/03-调试与验证/经验-TraeCN签到走渲染进程IPC直调不必点UI.md`（`verified`：走 `window.vscode.ipcRenderer.invoke` 的 `vscode:sandbox::main-invoke-fetchCheckinCreditsStatus` / `claimCheckinCredits`，不点 UI、对窗口可见性无依赖） |
| 把模板/书签/配置写进浏览器并在 Browser 工具里读回成功，用户却说「根本没有」；或不确定 Browser 工具连的是不是用户正在用的 Chrome | `03-通用/03-调试与验证/踩坑-浏览器工具连managed-headless-Chrome副本不能当用户真实浏览器验收.md`（`verified`：Browser 工具可能连独立 managed headless Chrome，`--user-data-dir` 与默认 Chrome profile 隔离；先核对 `list-windows` + Chrome 进程命令行，副本只能验页面逻辑，真实交付用带注入入口或真实窗口回读，未验证就标【未验证】） |
| 双碳若依 Vue3 生成器直出审核页手改：搜索区缺申请人/审核人下拉、表格结构异常或姓名列不显示、取消按钮文案不对 | `01-前端/04-框架与组件/踩坑-审核页手改把搜索控件放进el-table与漏列.md`（`needs-review` 2026-12-19：`<el-form-item>` 只能放上方 `el-form`，塞进 `<el-table>` 列之间会结构错误/不显示；id 列改姓名必须补 `prop="applicantName/approvedName"` 列；按钮文案按题面写「取消」；改完跑 `npm run build:prod`） |
| 查一个软件装没装，Program Files、卸载注册表、开始菜单都找不到（如 Adobe XD）；或看到 `C:\Users\<用户>\xxx` 以为东西在 C 盘 | `03-通用/03-调试与验证/踩坑-传统路径与卸载表查不到的应用先补查Get-AppxPackage.md`（`verified` 2026-12-19：Appx/MSIX 包装在 `C:\Program Files\WindowsApps\`，用 `Get-AppxPackage -Name '<包名>'` 查；`C:\Users\<用户>\.dsh` 是 Junction 指向 `D:\DevCache\.dsh`，看 `Get-Item` 的 LinkType/Target） |
| 用户只用口语说软件名（如「用 XP 这个软件做…」），希望技能总闸自动命中对应技能；或改了 skill-router 的触发词 | `03-通用/02-AI协作与提示词/规则-技能总闸新增触发词要同步索引并match实测.md`（`verified` 2026-12-19：改 `D:\Skills\skill-router\router.py` 的 `TRIGGERS` 加短语触发词，别加裸 `xp` 会被 export/expert 子串误命中；改完必须 `router.py sync`，再用用户原话多写法 `router.py match` 确认排第一） |
| VSCode 里 Live Server 的 `Open with Live Server` / `Stop Live Server` 点击都像没反应 | `03-通用/03-调试与验证/踩坑-VSCode-LiveServer菜单无效是未打开文件夹工作区.md`（`verified` 2026-12-20：只打开单个 HTML、没有文件夹工作区时，`appModel.js` 的 `Golive()` 因 `workspaceFolders` 为空直接报 `Open a folder or workspace...` 并返回；服务未启动时 `GoOffline()` 只提示未运行，且 `liveServer.settings.donotShowInfoMsg=true` 会抑制该提示。用“文件 → 打开文件夹”打开具体项目目录后恢复，无需重装插件或改 HTML） |
| 微信开发者工具里 uni-app 项目反复跳回「小游戏模式」、报 `game.json: 未找到 game.json 文件`，切到小程序后又弹回 | `03-通用/03-调试与验证/踩坑-微信开发者工具反复跳回小游戏模式查compileType与项目缓存.md`（`needs-review` 2026-12-20：除 AppID 账号类型外，还要查产物 `project.config.json` 的 `compileType`、`WeappLocalData` 的项目列表记录与单项目设置缓存 `project2_<路径>`，以及导入时左侧入口是否误选「小游戏」；清缓存前须完全退出工具） |
| 要彻底卸载清空微信开发者工具并装回原路径，或想拿官方最新稳定版安装包链接 | `03-通用/03-调试与验证/经验-微信开发者工具官方版本接口与静默卸载重装.md`（`verified` 2026-12-20：稳定版地址取 `devtools.wxqcloud.qq.com.cn/WechatWebDev/nightly/versions/config.json`；NSIS 支持 `卸载微信开发者工具.exe /S` 与 `安装包 /S /D=<原路径>`；卸载器不删 `%LOCALAPPDATA%` 与 `%APPDATA%` 下同名目录，需手动删） |
| 想让授权服务不占后台、只在打开软件时启停，或 3ds Max 双击快捷方式自动起授权服务且不弹黑框 | `03-通用/03-调试与验证/经验-第三方授权服务改手动并用隐藏VBS启动器随程序启停.md`（`verified` 2026-12-26：授权服务 `Set-Service -StartupType Manual`；快捷方式改 `wscript.exe //B //Nologo launch.vbs`，VBS 内 `sc start` → 启动主程序等待 → 无残留时 `sc stop`；3ds Max 2026 的 Access/CER 可禁、FlexNet 保持自动） |
