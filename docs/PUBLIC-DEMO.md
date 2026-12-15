# 公开策略轨迹回放 / Public policy replay

公开入口：[中文回放](https://anabranch-core.cbnv.me/) · [English replay](https://anabranch-core.cbnv.me/en/)

完整文档：[中文](https://docs.cbnv.me/anabranch-core/) · [English](https://docs.cbnv.me/anabranch-core/en/)

## 执行边界

构建脚本用 Java 8 目标编译仓库原有的 `Policy.java`、`Stats.java`、`Source.java`、`ChunkRef.java` 和独立的 `demo/PolicyReplay.java`，在桌面 JVM 中调用真实 `Policy.fastestFirst()`、`Policy.weighted()`、`pick()` 与 `onFailure()`。生成器不创建 `Engine`；源地址解析回调一旦被调用即报错。

三组原创固定输入分别覆盖无速度历史的冷启动、8/6/3 MiB/s 的样例 EMA、三个独立失败输入以及显式过滤禁用源后的再次选源。两种策略各自产生一条轨迹，共 32 条记录。每条记录包含当时的候选源、权重、EMA、在途数、连续失败数、分块坐标和 Java 返回结果。

页面只显示这些记录，提供场景选择、策略切换、上一步、下一步、播放、暂停、重置、键盘进度滑块和直接选择步骤。切换语言保留查询参数、锚点与当前回放位置。输入选择限于已生成的样例，不支持任意修改数值后假装重新执行 Java。

这里没有真实下载、TLS 握手、吞吐测速、aria2、后台服务或文件写入。失败场景是独立的策略调用输入，不代表实际发生了重试或完成了端到端故障恢复；禁用源由样例调用方显式过滤，`Policy` 本身只读 Stats。库的真实 HTTP、续传、限速和原生下载能力仍以原测试为准。

## 构建与核验

需要支持 `--release 8` 的 JDK、Python 3.10+ 和 Node.js 22+。原 CI 使用 JDK 17/21；本次本机完整回归使用 JDK 17。宿主默认 JDK 25 的旧卡源预算用例在探测阶段发生读超时，失败证据保留，不以它代替匹配原 CI 运行时的成功结果。

```sh
sh tools/run-checks.sh
python3 tools/public_demo.py build --out /tmp/anabranch-policy-site
python3 tools/public_demo.py verify --out /tmp/anabranch-policy-site --source-sha "$(git rev-parse HEAD)"
python3 -m http.server --bind 127.0.0.1 --directory /tmp/anabranch-policy-site 4173
```

输出必须是仓库外的新目录；构建器不清空已有目录。本地构建明确标为 `local-preview`。完整检查保留原 Java 8 编译、20 文件核心边界及四套真实回归，另执行 18 项公开产物契约，其中包含实际 Java 输出、第二次执行的字节一致性和篡改/缺文件/多文件/符号链接/错误源码版本的拒绝用例。

站点通过严格文件清单发布：中英首页、本地 JS/CSS/原创 SVG、完整 JSON 轨迹、源码回执、四个实际核心 Java 源文件及生成器、原始完整许可文件、已知旧文档路径重定向和 CNAME。没有打包第三方脚本或字体。页面只请求同源轨迹文件；校验 SHA-256、256 KiB 上限和 8 秒读取预算后才启用交互。许可与源码链接在禁用 JavaScript 时仍可使用。

`demo-info.json` 包含完整 sourceCommit/sourceTree、构建模式、源码输入摘要和轨迹摘要；正式 workflow 还记实际 run ID/attempt。`publication-files.json` 逐文件记录字节数与 SHA-256，覆盖除清单自身以外的整个站点。清单不是独立签名：线上验收须先从精确成功 CI 取得 `github-pages` 产物、核对 API 提供的归档摘要，再比对固定线上 URL 的全部文件，不能仅信页面自报的 SHA。验证器还把固定域名、资源/源码副本、重渲染首页与再次执行真实 Java 的输出逐项比较；即使修改产物后同步改写清单摘要，仍会拒绝。

## 发布门禁

`.github/workflows/public-demo.yml` 只允许手动在 main 上触发，输入完整 `source_sha`，默认 `publish=false`。它要求输入等于 workflow SHA 和当前远端 main，提交签名有效，且同 SHA 的原 `checks.yml` push 工作流已经完整成功；原 JDK 17/21 与 aria2 宿主检查不被此演示替代。

通过后重新运行原完整检查，构建并校验整个站点，再上传唯一完整 Pages 产物。`publish=true` 的部署任务在发布前再次确认远端 main 未变化。不要只上传重定向小页覆盖整站，也不要为发布而跳过原检查。文档快照继续由原 `docs-pages.yml` 发布到中央站，与演示产物分开。

## 旧文档兼容

构建器从真实文档 Markdown 路径生成已知 `/docs/`、`/api-reference/` 及其英文对应路由的静态重定向，保留原 `.html` 和目录入口，并保留架构图页面入口。每页的 canonical 和目标域名/路径固定在对应中央文档页；查询参数只能成为目标查询，不能更改域名。JavaScript 模式保留 query/hash；禁用 JavaScript 时显示明确可点击链接，并说明参数与锚点不会自动带过去。

原域名的 `/` 与 `/en/` 用作回放首页，顶部提供完整文档入口。中央文档主题仅中立项目根首页按语言偏好导流；明确中英文深链尊重 URL。语言菜单仅对真实另一语言对应页补回遗漏的 query，保留目标 hash 和既有路由钩子的拒绝语义；普通首页链接、外链、跨项目路径与显式目标查询保持原行为。存储被禁止时本项目外观逻辑保留默认与本页切换；第三方 VitePress 首屏存储脚本的既有异常不在本轮修改范围。

## English

The build compiles the unchanged repository Java policies for Java 8, then executes `Policy.fastestFirst()`, `Policy.weighted()`, `pick()`, and `onFailure()` in `demo/PolicyReplay.java`. Three original fixed input sets produce 32 records. Each includes the candidate list, weights, sample EMAs, in-flight counts, failure counts, chunk coordinates, and the actual Java return value. The fixture never creates an Engine; its URL resolver deliberately throws if called.

The bilingual browser UI replays these records. It supports scenario and policy selection, previous/next, play/pause, reset, a keyboard slider, and direct step selection. Language changes retain the query, fragment, and replay position. The page does not run another implementation of the policies or accept arbitrary numerical inputs while claiming to execute Java.

No download, TLS handshake, throughput measurement, aria2 session, backend service, or file write occurs in the demo. Failure inputs are separate policy observations, not evidence of actual retries or end-to-end recovery. The caller fixture explicitly filters a disabled source; the policy itself does not mutate Stats. Existing Java and native integration tests remain the evidence for real downloader behavior.

Use the commands above with a JDK supporting `--release 8`, Python 3.10+, and Node.js 22+. Output must be a new directory outside the repository. Local artifacts say `local-preview`; publication requires a clean exact main checkout in the manual workflow. The original check retains Java 8 targets, the 20-file core boundary, and all four existing suites. Eighteen added tests cover actual Java choices, deterministic output, source identity, and rejection of tampering, missing/extra files, and symlinks. Local full checks passed on JDK 17; the earlier default-JDK-25 probe timeout remains recorded separately.

The payload includes the complete Apache-2.0 license text, the NOTICE file, attribution records, actual Java source, and unminified first-party JS/CSS/SVG. No third-party scripts, fonts, or native binaries are included. The browser fetches only same-origin trace data and verifies its SHA-256, size limit, and read deadline before enabling replay. Source/license links remain available without JavaScript.

`demo-info.json` identifies the source commit/tree, input hashes, trace hash, build mode, and actual CI run/attempt. `publication-files.json` lists every payload file's size and SHA-256. These receipts are not independent signatures: validate them against the exact successful CI Pages artifact and its API archive digest, then compare the fixed live URLs.

The main-only manual workflow requires the exact signed main commit and a successful original `checks.yml` push run. It reruns the complete checks, uploads the whole site, and rechecks main before deployment. Documentation snapshots keep their existing separate workflow. Known old documentation paths retain fixed central targets and query/hash when JavaScript is available; no-JavaScript pages provide a visible fallback link. Explicit documentation language URLs take precedence over saved/browser preferences. Translated counterpart navigation retains query/hash without changing ordinary links.
