# 指南变更记录

## 2026-12-15：迁移第一方源码许可证至 Apache-2.0

- 变更：将根目录 `LICENSE` 替换为标准 Apache License 2.0 完整原文，新增根目录 `NOTICE`（CyberNova 版权、`anabranch-core` 为 Apache-2.0；可选 `anabranch-aria2` AAR 因静态链接 GNU aria2（`GPL-2.0-or-later` 含上游 OpenSSL 例外）等组件，整个二进制组合包按 `GPL-3.0-or-later` 分发），并在 `licenses/GPL-3.0.txt` 随附完整 GNU GPLv3 原文；移除原 `LICENSE-ADDITIONAL_TERMS-zh-CN.md`、`LICENSE-ADDITIONAL_TERMS-en.md` 与 `IMPLEMENTATION-GUIDE.zh-en.md`。
- 边界与说明：历史已发布版本仍按当时的 `AGPL-3.0-only` 及其附加条款有效，本次调整不溯及撤销既有授权。`meta.json` 改为 `Apache-2.0`；core Maven 发布元数据改 `Apache-2.0`、`anabranch-aria2` 保持 `GPL-3.0-or-later`；全仓第一方源码/脚本/测试/前端 SPDX 头统一改为 `Apache-2.0`；aria2 组合分发声明、对应源码包说明与公开回放许可清单同步改写（Apache-2.0 与 GPLv3 单向兼容，组合合法；core JAR 内不含 aria2）。
- 按用户要求移除纯标准 LICENSE 仓库的二次授权确认机制：删除 `sync-assets-licenses` 工作流、同步脚本与镜像触发配置；PR 模板改为一行标准许可说明；`CONTRIBUTING.md`、`README`、`AGENTS.md` 改为标准贡献表述（提交贡献即适用仓库许可；文档站原创文档另行适用 CC BY-SA 4.0）；`ASSETS_LICENSES.md` 去除状态标签与 `AUTH` 授权确认表，仅保留客观的维护者、AI 工具、上游与第三方组件（含 aria2 组合包 GPL-3.0-or-later 边界）、字体/Anime.js 资产记录，并保留文档独立许可记录小节。
- 引擎边界页与中英首页/契约页的许可表述同步更新；`repo-docs/modules/engine-and-aria2-boundary.md` 现按 `Apache-2.0` 描述 core 许可。

Synced through 4f4a268f6a91978225095f7d613f37942d9983a5（重试契约、架构图元数据、混合密钥交换与签名指引系列提交后的工作树；本次许可证迁移随后落地）。

## 2026-12-04：登记已验收的公开回放入口

- 演示源码为 `62b5339298efc9eca6a163268715a58fd6c7e2d0`；[原检查](https://github.com/CyberNova2333/anabranch-core/actions/runs/47168658682) 的 JDK 17/21 全套与复跑、aria2 真下载及提交信息检查全部成功；[完整 Pages 发布](https://github.com/CyberNova2333/anabranch-core/actions/runs/47169632426) 成功。
- 从该成功 CI 下载唯一 `github-pages` 产物，核对 GitHub API 给出的归档 SHA-256 与字节数，再执行源码绑定验证；线上 50 个完整文件与中英两个固定首页共 52 次比对全部一致。不是仅检查 HTTP 200 或自报回执。
- 真实线上桌面、手机竖屏触控、手机横屏及英文无 JavaScript 共 4 个回放场景通过。测试了场景/策略选择、单步、键盘滑块、播放/暂停/重置、失败返回和禁用源后的选择、保留 query/hash/步骤的语言切换；实际同源响应也与同一 CI 产物逐字节相符。
- 中英文旧文档首页、深链与无 JavaScript fallback 共 5 个场景通过；手机实际语言菜单往返保留 query/hash，单次切换各增加一个历史项，连续后退正确。验收等待实际语言 DOM 完成后断言；无 JavaScript 下保留并准确区分中央文档三个同项目脚本的预期 CSP 阻断，不能记成零网络事件。
- `meta.json` 现在登记正式演示 URL、`playground` 模式和中英离线回放标签。本次只更新入口元数据与本记录，线上演示仍对应上述源码提交，不为元数据另发运行时。演示仍不证明真实下载、TLS、吞吐、Android 或物理设备行为。

Synced through 62b5339298efc9eca6a163268715a58fd6c7e2d0（及本次入口登记）

## 2026-12-04：新增真实 Java 策略离线回放与旧文档兼容

- `demo/PolicyReplay.java` 用原有 Java 8 策略生成三场景、两策略共 32 个固定输入/返回记录；浏览器提供双语单步/播放/重置，明确不执行下载、TLS 或测速。
- 独立完整 Pages 产物包括源码回执、文件摘要、原始完整许可及已知文档路径重定向；发布要求精确签名 main 与原检查成功，部署前再核对主线。
- 文档主题按真实 base 尊重明确语言深链，只在中立首页按偏好选语言；精确对应页菜单保留 query/hash 与原路由拒绝语义。
- 验证：JDK 17 匹配原 CI 的完整检查退出 0，原 21+33+13+10 项及初版 16 项通过；复审补齐发布字节与实际源码/Java 重生成输出绑定后，最终 18 项专项通过；语言回归 14 项和真实 base 文档构建通过；首轮 6 个真实桌面/手机/横屏/窄屏/无 JS 回放场景通过。默认 JDK 25 的旧预算测试在探测阶段失败，原证据保留；没有调整原断言/超时或修改核心/TLS。
- 这些是本机构建验收，不把源码回执自身视为独立签名，也不提前宣称公网部署成功；线上结果按精确 CI 产物与固定 URL 另行核验。

Synced through c78511e58b27d7fb697a4188854a23ca0bceb28f（及本次回放工作树）

## 2026-12-03：下载器混合密钥交换

- Java HTTPS、原生 TLS 和原生 SFTP 均在连接建立时指定所属协议的混合组。HTTPS 拒绝明文重定向，保留证书与主机名验证。JDK 25 与原生 OpenSSL 的回环传输、Range/重定向及不兼容对端拒绝已验证。JDK 17 的限制见引擎说明。SFTP 默认依赖已钉到含混合交换的 libssh2 开发提交；两个 ABI、两种原生组合均完成 SFTP 文件下载，经典组或错误主机指纹均被拒绝。

Synced through 75ffbbffd14fdaf8d67bec58fa55e68e3fe4d70d（合并本地 WIP 工作树）

## 2026-12-03：补审 HTML 架构图与项目元数据

- 触发：补齐前轮正文审查未覆盖的生成 HTML，采用 `foreground patch`；本节只涉及图示、生成源和项目元数据。
- 内容校准：将 Git 镜像与 SSH 签名图替换为 Java/Android 分块下载流程，明确 Engine、SourceSet/Policy、续传与条件摘要校验，并将 aria2 JNI 画为独立 API。
- 可维护来源：新增 `docs-site/diagrams/architecture.json` 保存项目节点、连线、详情及源码定位；使用 `python3 docs-site/scripts/render-architecture.py` 更新图示，`--check` 检查同步。保留原 HTML 中所有第三方脚本与样式的原始字节。
- 元数据：核对定位、能力与标签，将正式文档及架构图链接指向 `docs.cbnv.me`；保留项目体验入口，不设置重定向。远端仓库简介与标签由统一维护步骤另行处理，本节不宣称已同步。
- 已执行验证：生成器 --check、SVG 解析、节点和连线端点校验通过；独立临时页面在已有浏览器中逐一验证全部节点详情和路径探查，无页面脚本错误。 图示验证不代替业务全量测试、真实上游联调或设备验收。
- 交付边界：保留原有未提交工作；未提交、推送、部署或改动 DNS。

Synced through c78511e58b27d7fb697a4188854a23ca0bceb28f（基于该提交及本次读取的当前工作树；图示与元数据修正尚未提交）。

## 2026-12-02：落实重试决策契约并限定统计与取消承诺

- 触发：文档与实现存在差异；采用 `foreground patch`。保留 `Policy.Decision` 的公开语义，在调度器落实决策，而不是删除已公开的 `RETRY_SAME` / `SWITCH_SOURCE` 区别。
- `RETRY_SAME` 固定使用仍可用的失败源，不再次交给 `pick`；若该源已被其他块禁用，则只在仍可用的源中重新选择。`SWITCH_SOURCE` 排除本次失败源，无其他可用源时该块失败，错误向下载调用传播，并保留 `.part` / `.meta` 供后续续传。
- 明确兼容性边界：默认单源或最后一源在第二次失败请求换源时结束，不继续用同一源耗尽最多 6 次预算；次数与时间预算是上限，不保证一定耗尽。没有绕过禁用、次数或耗时约束。保留 `Listener.onSourceSwitch` 对同源重试的原有通知约定。
- 修正 `transferredBytes` 为本次成功完成块的字节数，排除续传已完成块和失败尝试流量；取消的约 50 ms 响应仅限令牌桶等待及退避，不覆盖阻塞式 HTTP 读，说明默认连接 / 读取超时 15 / 30 秒。
- 行为验证：补充加权轮询策略和始终选首项策略的 `a,a,b` 尝试序列、同源及换源通知、单源首轮请求换源与默认第二次换源、异常传播和续传文件保留断言。旧停滞镜像夹具的单字节探测超时先在原实现与原测试中独立复现，再仅对探测放行，使原失败预算测试实际进入数据传输。
- 验证结果：`sh tools/run-checks.sh` 连续四轮全部退出 0；每轮均包含 Java 8 核心及 aria2 编译、19 文件边界检查，以及 `SingleSourceTest` 21/0、`MultiSourceTest` 47/0、`ThrottleTest` 13/0、`Aria2FailoverTest` 10/0。`validate_repo_docs.py --lite` 和 `pnpm --dir docs-site run docs:build` 均退出 0。
- 范围：未改 C++、Android 或原有 aria2 打包工作树修改；没有运行 NDK 构建或设备测试。2026-11-15 的 31/2 记录保留为历史证据，不再代表本次结果。未提交、推送或发布。

Synced through c78511e58b27d7fb697a4188854a23ca0bceb28f（本次重试及文档修正在工作树；不声明已发布）。

## 2026-11-15：升级为 Standard 模式并重置全仓文档体系

- 模式升级：将 `repo-docs/` 从 Lite 扩展为 Standard 模式，新增 `modules/scheduling-and-failover.md`、`modules/resume-and-integrity.md`、`modules/engine-and-aria2-boundary.md` 与 `glossary.md`，补全中层行为机制、常量契约与边界示例。
- 事实校准：按源码重写主流程演练与代码地图，核实 `Downloader.Builder` 参数、`Source.maxChunks` 现状、`.meta` v2 协议、`Aria2Downloader` 串行与 dead-man's switch 机制，并清理 `docs-site` 中全部与仓库无关的样板幻觉文案。
- 载体协同：`docs-site` 采用 VitePress `guideLinks` 与 `@include` 直接复用本目录的运行走读与代码地图；同时迁移并移除过时草案 `docs/DESIGN.md`，保留 `docs/RELEASING.md` 与 `docs/ARIA2.md`。
- 验证记录：实测 `sh tools/run-checks.sh` 在 Java 8 编译、`check-core-boundaries.py`（19 文件）与 `SingleSourceTest`（21/0）通过，在 `MultiSourceTest` 暴露 `31/2`（`testStalledSourceIsBoundedByBudget` 探头读超时）；同步执行 `validate_repo_docs.py` 与 `pnpm --dir docs-site run docs:build`。

Synced through 8c03cd4f5621acd4e7cbcf02cbcd4f85a61efb4f

## 2026-10-29：初建指南并统一 VitePress 入口

- 建立 `repo-docs/` Lite 指南、中英 README 路由表与 VitePress 站内集成，将源码验证命令与代码地图入口固定至仓库脚本与核查基线。
