# Anabranch Core 人员署名、AI 工具、代码与资产许可综合清单

**标准文件名：** `ASSETS_LICENSES.md`<br>
**项目名称：** `Anabranch Core`<br>
**开发、维护或联合推出主体：** `CyberNova`<br>
**上游仓库地址：** `https://github.com/CyberNova2333/anabranch-core`<br>
**项目主软件许可证：** [Apache License 2.0 (`Apache-2.0`)](./LICENSE)（第一方核心库与 `aria2/` 胶水；版权与组合声明见 [`NOTICE`](./NOTICE)。可选 `anabranch-aria2` 二进制组合包因静态链接 GNU aria2（`GPL-2.0-or-later` 含上游 OpenSSL 例外）等组件，整体按 `GPL-3.0-or-later` 分发，边界见 [`aria2/THIRD-PARTY-NOTICES.md`](./aria2/THIRD-PARTY-NOTICES.md)。历史已发布版本曾按当时的 `AGPL-3.0-only` 及其附加条款公开分发，本次调整不溯及撤销既有版本已授予的有效许可）<br>
**所对应的仓库版本及发行物：** `main` 分支（基于本次许可证迁移工作树）<br>
**记录覆盖范围及尚未核实部分：** 已核实本仓库全部受 Git 跟踪的纯 Java 8 核心库（`src/io/anabranch/`，零第三方依赖）、可选 `aria2/` Java 胶水与原生构建脚本、`tools/` 守卫脚本（CyberNova 唯一著作权并统一按 `Apache-2.0` 授权）、`docs-site/` 自托管字体与脚本，以及 `.github/workflows/build-aria2.yml` 钉死的全部 11 个原生静态依赖与构建组件源码包许可。OpenSSL 已使用 3.5.9（Apache-2.0），与 GPLv3/LGPLv3 组合无链接许可冲突。未核实范围：宿主 JDK/Android SDK 与仅由手动 workflow 构建产生的未入库 AAR 二进制（发布时须随同对应源码归档一并核验）。<br>
**清单最后更新日期：** `2026-12-15`

> **填写状态：本清单已依据本仓库实际文件、Git 提交历史与各上游/字体原始许可文本核实填写。** 本清单如实记录已核实范围与未覆盖范围，不扩大或缩减任何上游有效许可证授予的权利，也不以列名方式向第三方材料追加限制。

**法律效力与载体说明**

1. 本清单记录事实及授权依据，不由登记、标签、Git 字段或 `meta.json` 自行产生版权、转让或代表权限；真实声明的效力与覆盖范围依各材料适用的有效许可证及其版权法判断。
2. 下游可改用其他合规载体，无须沿用本文件格式或工作流。与实际采用材料有关、依法或依有效许可应保留的版权、许可、免责、`NOTICE` 和合理署名，仍须按该依据保留；原许可要求完整文本或特定位置、方式的，链接和摘要不能代替。
3. 仓库内既有的 `NOTICE`、`LICENSE`、`THIRD-PARTY-NOTICES.md`、`licenses/` 及 `LICENSES/` 等文件继续原样保留并在此索引；不因采用本清单而删减应保留原文。

## 一、本项目人类作者与贡献者 (Project Human Authors & Contributors)

依据当前可核实的 Git 历史、仓库权利记录与 `meta.json`，分别记录本项目维护者、原作者与上游历史贡献者的真实角色。`Author`、`Committer`、`Co-authored-by` 与版权持有人并不当然相同。

### 1.1 主体、角色与贡献记录

| 记录编号 | 姓名、笔名或组织名称及真实角色 | Git 或平台账户关联 | 实际贡献及材料范围 | 提交、PR 或其他事实依据 |
| --- | --- | --- | --- | --- |
| `P-01` | CyberNova（项目维护者、原作者、版权持有人、许可人；Git 角色：Committer, Author） | `https://github.com/CyberNova2333` / `295488275+CyberNova2333@users.noreply.github.com` | 本仓库由 CyberNova 原创编写的纯 Java 核心库（`src/`）、`aria2/src/` Java 胶水、`aria2/native/` JNI 胶水与构建脚本、`tools/` 守卫脚本及文档（全部已跟踪提交至当前版本） | 本仓库 Git 完整提交历史及根目录 `meta.json` |

### 1.2 应保留的项目材料声明

| 对应材料或主体编号 | 应保留的具体版权、许可或合理署名内容及依据 | 实际承载文件或界面 | 适用范围与允许的调整方式 |
| --- | --- | --- | --- |
| `P-01` | Apache-2.0 完整原文、NOTICE 版权与组合声明、合理署名与项目来源声明（依据 Apache-2.0 第 4 条及 NOTICE 要求） | `LICENSE`、`NOTICE`、`ASSETS_LICENSES.md` 及各原创源文件 SPDX 头 | 适用于本项目第一方 Apache-2.0 适用材料；下游可改用等效合规载体 |
| `P-01` / `aria2/` | 可选原生后端 `anabranch-aria2` 组合分发说明与第三方原文索引（组合二进制整体 `GPL-3.0-or-later`） | `aria2/THIRD-PARTY-NOTICES.md` 及 AAR 内 `META-INF/licenses/` | 仅当分发含 `libaria2-*.so` 的 `anabranch-aria2` AAR 时适用；纯 Java `anabranch-core` 不涉及 |

## 二、AI Agent 与自动化辅助工具 (AI Agents & Automated Assistants)

本分区记录工程中实际使用的 AI 辅助工具和相关技术账户。AI 工具与技术账户不作为独立的版权许可授权主体，权属与许可按实际人类权利人及有效许可判断。

| 工具记录编号及工具类别或名称 | 技术账户、机器人或环境标识 | 经核实的使用、控制或提交上下文 | 辅助范围及相关提交或材料 | 实际主体或组件记录关联 | 核实情况与必要说明 |
| --- | --- | --- | --- | --- | --- |
| `T-01`；Claude（AI 编程辅助工具） | `noreply@anthropic.com` | 在人类维护者（`P-01` CyberNova）指令、审阅与提交操作下参与工程辅助（Git 字段角色：Co-authored-by） | 代码草拟、重构、文档整理、测试编写与代码审查辅助（以 Git 历史 `Co-authored-by` / 工具记录为准） | `P-01`（工具本身非版权许可授权主体） | 已核实 Git 历史中存在该工具签名记录；工具及技术账户本身不标注许可同意状态，权属与许可按实际人类权利人及有效许可判断 |
| `T-02`；Codex（AI 编程辅助工具） | `noreply@openai.com` | 在人类维护者（`P-01` CyberNova）指令、审阅与提交操作下参与工程辅助（Git 字段角色：Co-authored-by） | 代码草拟、重构、文档整理、测试编写与代码审查辅助（以 Git 历史 `Co-authored-by` / 工具记录为准） | `P-01`（工具本身非版权许可授权主体） | 已核实 Git 历史中存在该工具签名记录；工具及技术账户本身不标注许可同意状态，权属与许可按实际人类权利人及有效许可判断 |
| `T-03`；gemini-code-assist（AI 编程辅助工具） | `200291788+gemini-code-assist@users.noreply.github.com`（https://github.com/apps/gemini-code-assist） | 在人类维护者（`P-01` CyberNova）指令、审阅与提交操作下参与工程辅助（Git 字段角色：Co-authored-by） | 代码草拟、重构、文档整理、测试编写与代码审查辅助（以 Git 历史 `Co-authored-by` / 工具记录为准） | `P-01`（工具本身非版权许可授权主体） | 已核实 Git 历史中存在该工具签名记录；工具及技术账户本身不标注许可同意状态，权属与许可按实际人类权利人及有效许可判断 |
| `T-04`；Kimi（AI 编程辅助工具） | `noreply@moonshot.cn` | 在人类维护者（`P-01` CyberNova）指令、审阅与提交操作下参与工程辅助（Git 字段角色：Co-authored-by） | 代码草拟、重构、文档整理、测试编写与代码审查辅助（以 Git 历史 `Co-authored-by` / 工具记录为准） | `P-01`（工具本身非版权许可授权主体） | 已核实 Git 历史中存在该工具签名记录；工具及技术账户本身不标注许可同意状态，权属与许可按实际人类权利人及有效许可判断 |
| `T-05`；DeepSeek（AI 编程辅助工具） | `noreply@deepseek.com` | 在人类维护者指令、审阅与提交操作下参与工程辅助（Git 字段角色：Co-authored-by） | 见本仓库 Git 提交历史 `Co-authored-by` / 工具记录 | 待关联实际人类主体（工具本身非版权许可授权主体） | 由工作流自 Git 历史自动登记；工具本身不标注许可同意状态，权属与许可按实际人类权利人及有效许可判断 |
| `T-06`；ChatGPT（AI 编程辅助工具） | `noreply@openai.com` | 在人类维护者指令、审阅与授权提交操作下参与工程辅助（Git 字段角色：Co-authored-by） | 原创静态策略回放、Java 固定样例、构建校验、文档兼容与回归测试 | `P-01`（工具本身非版权许可授权主体） | 记录实际辅助范围；不为工具登记许可同意状态 |

## 三、上游基线、依赖与第三方代码组件（含原始作者与贡献者） (Upstream Baselines, Dependencies & Third-Party Code Components)

本分区登记本仓库实际引入、分叉、快照化、内嵌或作为关键依赖使用的上游与第三方代码组件。组件未出现在 Git 提交历史中，不减少其权利人已有权利或应保留声明。

### 3.1 代码组件与原始作者主清单

| 组件编号及名称 | 类型与实际引入方式 | 仓库位置、发行物位置或调用关系 | 上游来源及所采用版本、提交或归档标识 | 原始作者、版权持有人及相关贡献署名出处 | 实际核实范围与备注 |
| --- | --- | --- | --- | --- | --- |
| `C-01`；aria2 1.37.0（含内置 wslay） | 可选原生后端构建期静态链接上游源码（不入库，SHA-256 硬校验拉取） | `aria2/native/build-aria2.sh`、`.github/workflows/build-aria2.yml` → 可选 `anabranch-aria2` AAR（不影响纯 Java `anabranch-core`） | https://github.com/aria2/aria2（release-1.37.0，SHA-256 钉死于 `build-aria2.yml`） | Tatsuhiro Tsujikawa & aria2 Contributors（内置 wslay 为 MIT） | 已核实构建配方与 `aria2/THIRD-PARTY-NOTICES.md`；未直接入库上游源码，发版时通过对应源码包一并提供 |
| `C-02`；OpenSSL 3.5.9 LTS | 可选原生后端构建期静态链接 TLS/加密库（不入库，SHA-256 硬校验拉取） | `.github/workflows/build-aria2.yml`、`aria2/native/build-aria2.sh` → `libaria2-{openssl,gnutls}.so` | https://github.com/openssl/openssl（`openssl-3.5.9.tar.gz`，SHA-256 `603f5602e2ee...`） | The OpenSSL Project Authors（`LICENSE.txt`） | Apache-2.0（OpenSSL 3.x），与 GPLv3/LGPLv3 组合无链接许可冲突 |
| `C-03`；GnuTLS 3.8.14 / leancrypto 1.9.1 / libtasn1 4.21.0 / nettle 3.10.2 / GMP 6.3.0 / libxml2 2.9.14 / libssh2 1.11.2_DEV（上游提交 `2310526e5b594cf933ebffbe8e012129b87d137f`） / SQLite 3.44.2 / zlib 1.3.1 | 可选原生后端构建期静态链接依赖集（不入库，SHA-256 硬校验拉取） | `.github/workflows/build-aria2.yml` → `libaria2-{openssl,gnutls}.so`（`ARIA2_SLIM=1` 时裁剪 libxml2/SQLite/libssh2） | 各上游发布源或固化的开发提交（对应 SHA-256 见 `build-aria2.yml` 与 `aria2/THIRD-PARTY-NOTICES.md`） | 各上游项目版权持有人（见 AAR `META-INF/licenses/` 原文） | 已核实全部许可证与 GPLv3 组合兼容（LGPL-2.1-or-later、LGPL-3.0-or-later OR GPL-2.0-or-later、MIT、BSD-3-Clause、Public Domain、Zlib） |
| `C-04`；Anime.js 4.5.0 | 第三方内嵌脚本（静态复制） | `docs-site/.vitepress/theme/vendor/animejs/` | https://github.com/juliangarnier/anime（v4.5.0） | Julian Garnier（`Copyright (c) 2025 Julian Garnier`） | 已核实仓内随附 MIT 许可原文与静态脚本文件；未修改上游逻辑 |

### 3.2 原始许可、本地修改与组合边界

| 组件编号 | 原始部分的有效许可证及完整文本位置 | 本地新增或修改部分及其有效授权 | 构建、链接或交互方式与适用边界 | 原始材料的状态 |
| --- | --- | --- | --- | --- |
| `C-01` | GPL-2.0-or-later（随包保留 `COPYING` 与 `LICENSE.OpenSSL`；wslay 为 MIT） | 本项目以 `aria2/native/hybrid-tls.patch` 等在构建期对私有源码副本打补丁；`aria2/native/aria2_jni.cpp` 与 `aria2/src/` 为 `Apache-2.0` | 静态链接组成可选 `libaria2-{openssl,gnutls}.so` 与 AAR；组合二进制整体按 `GPL-3.0-or-later` 分发（Apache-2.0 与 GPLv3 单向兼容），不将原 `aria2` 改授 `Apache-2.0` | 遵循原上游许可证 |
| `C-02` | Apache-2.0（`openssl-src/LICENSE.txt`） | 无源码修改（静态配置编译） | 与 `aria2`（GPLv3）、`GnuTLS`/`nettle`/`GMP`（LGPLv2.1+/LGPLv3+）及本项目 `Apache-2.0` 胶水均原生兼容 | 遵循原上游许可证 |
| `C-03` | LGPL-2.1-or-later / LGPL-3.0-or-later / MIT / BSD-3-Clause / Public Domain / Zlib（见 `aria2/THIRD-PARTY-NOTICES.md`） | 无源码修改（leancrypto 的 Android 熵源接入以构建期补丁应用于私有副本） | 静态链接入可选 `.so`；全部许可均与 GPLv3 组合兼容 | 遵循原上游许可证 |
| `C-04` | MIT（`docs-site/.vitepress/theme/vendor/animejs/LICENSE.md`） | 无本地源码修改（原样静态内嵌） | 作为独立前端／文档站动效库静态分发，与 Apache-2.0 兼容 | 遵循原上游许可证 |

### 3.3 需保留的许可、NOTICE 与版权声明索引

| 组件编号 | 声明类别及原始出处 | 实际随附或提供位置 | 原许可要求保留的内容和适用范围 | 载体安排说明 |
| --- | --- | --- | --- | --- |
| `C-01` | GPL 许可全文、wslay MIT 声明与对应源码归档 | `aria2/THIRD-PARTY-NOTICES.md`、AAR 内 `META-INF/licenses/` 及同 Release `corresponding-source.tar.gz` | 保留 `GPL-3.0.txt`、`aria2/COPYING`、`wslay/COPYING` 并随 Release 提供完整对应源码包 | 由 `aria2/native/collect-licenses.sh` 自动提取入 AAR，缺一即构建失败 |
| `C-02` | Apache-2.0 许可全文 | AAR 内 `META-INF/licenses/OpenSSL/LICENSE.txt` | 随二进制 AAR 复制 Apache-2.0 许可全文并随对应源码包提供原 tarball | 由 `collect-licenses.sh` 自动从 pinned 源码提取 |
| `C-03` | 各组件完整许可与版权声明原文 | AAR 内 `META-INF/licenses/{GnuTLS,libtasn1,leancrypto,nettle,GMP,libxml2,libssh2,SQLite,zlib}/` 与 `INDEX.txt` | 二进制分发时须完整保留所有上游版权声明与许可原文 | 由 `collect-licenses.sh` 自动打包入 AAR |
| `C-04` | MIT 版权与许可声明 | `docs-site/.vitepress/theme/vendor/animejs/LICENSE.md` | 随源代码及静态站点分发保留原版权声明与 MIT 许可全文 | 随仓提供完整 `LICENSE.md` / `animejs-MIT.txt` 文本文件 |

## 四、独立美术、字体与项目标识资产 (Independent Artwork, Fonts & Project Identifier Assets)

本分区登记可独立识别的美术图形、Logo、图标、字体及其他静态资产，区分许可与使用边界。

### 4.1 资产、来源与许可清单

| 资产编号、名称及类别 | 实际文件、来源与所采用版本 | 作者、版权持有人及可核实依据 | 实际有效许可证或具体授权及完整文本位置 | 是否为项目标识、随包方式及替换情况 | 适用范围、修改与尚待核实事项 |
| --- | --- | --- | --- | --- | --- |
| `A-01`；IBM Plex Sans（文档站自托管字体） | `docs-site/.vitepress/theme/fonts/ibm-plex-sans-latin-*.woff2`；来源：IBM Plex Sans | IBM Corp.（见同目录 `IBM-Plex-Sans-LICENSE.txt`） | SIL Open Font License 1.1（`docs-site/.vitepress/theme/fonts/IBM-Plex-Sans-LICENSE.txt`） | 否（非项目标识）；随 `docs-site` 构建静态分发；可由下游自由替换 | 按 SIL OFL 1.1 随文档站构建与浏览分发；未修改字形 |
| `A-02`；JetBrains Mono（文档站自托管字体） | `docs-site/.vitepress/theme/fonts/jetbrains-mono-latin-500-normal.woff2`；来源：JetBrains Mono | The JetBrains Mono Project Authors（见同目录 `LICENSE-jetbrains-mono.txt`） | SIL Open Font License 1.1（`docs-site/.vitepress/theme/fonts/LICENSE-jetbrains-mono.txt`） | 否（非项目标识）；随 `docs-site` 构建静态分发；可由下游自由替换 | 按 SIL OFL 1.1 随文档站代码块渲染使用；未修改字形 |

### 4.2 字体与其他资产的专门条件记录

以下版权声明与保留字体名称（RFN）均**逐字核对自本仓库实际随附的许可原文文件**，不从品牌名或文件名推定。

| 资产编号 | 实际保留的版权、许可及署名资料 | 保留字体名称或其他专门条件 | 本地修改及其许可要求 | 实际提供或展示方式 |
| --- | --- | --- | --- | --- |
| `A-01` | `Copyright 2019 IBM Corp. All rights reserved. IBMPlexSans-Italic[wdth,wght].ttf: Copyright 2019 IBM Corp. All rights reserved.`；全文见 `docs-site/.vitepress/theme/fonts/IBM-Plex-Sans-LICENSE.txt` | 未声明保留字体名称（无 RFN）；不得单独售卖字体文件本身，衍生字体须续用 SIL OFL 1.1 | 无本地字形修改（仅原样自托管 WOFF2） | 随源码仓库与 `docs-site` 主题字体目录同目录保留完整 OFL-1.1 原文 |
| `A-02` | `Copyright 2020 The JetBrains Mono Project Authors (https://github.com/JetBrains/JetBrainsMono) JetBrainsMono-Italic[wght].ttf: Copyright 2020 The JetBrains Mono Project Authors (https://github.com/JetBrains/JetBrainsMono)`；全文见 `docs-site/.vitepress/theme/fonts/LICENSE-jetbrains-mono.txt` | 未声明保留字体名称（无 RFN）；不得单独售卖字体文件本身，衍生字体须续用 SIL OFL 1.1 | 无本地字形修改（仅原样自托管 WOFF2） | 随源码仓库与 `docs-site` 主题字体目录同目录保留完整 OFL-1.1 原文 |

### 4.3 项目标识与既有许可边界

本仓库不含独立二进制 Logo 资产；项目名称 `Anabranch Core` 及包坐标前缀 `io.anabranch.*` 的真实来源陈述与命名空间边界依商标法与诚实信用原则判断，不由本清单增设许可条件。

### 静态策略回放发布范围 / Static policy replay publication scope

- `demo/` 的 Java 固定样例、HTML、JS、CSS 与原创线条图 `mark.svg`，以及 `tools/public_demo.py`、`tools/test_public_demo.py` 为本项目第一方软件材料，沿用本项目 Apache-2.0；不借文档独立授权改授软件。
- 浏览器产物只分发这些第一方资源、固定输入/输出记录、实际核心 Java 源文件、生成器和原始完整许可文本。不打包可选 aria2 二进制、第三方脚本、字体或其构建依赖；系统字体不作为文件分发。
- The replay contains first-party code, an original line graphic, fixed input/output records, actual Java sources, and complete original license texts. It does not redistribute aria2 binaries, third-party scripts, or font files. Existing third-party records above retain their original component scopes.

### 文档独立许可记录 / Documentation licensing record

- **材料与边界 / Materials and scope**：`docs-site/` 中实际纳入官方文档站的原创文档表达（含由 `docs/`、`repo-docs/` 等来源引入的原创正文，以及其编译后的等同表达）；仅限 CyberNova 享有相应许可权的内容。软件代码及代码示例、构建脚本、配置、主题组件、第三方材料、字体及项目标识等继续依各自适用许可。
- **许可证 / License**：保留原有效许可；另行授予非排他性的 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 授权。该授权不撤销、替代或限制此前已经有效授予的任何许可。
- **发布边界 / Publication**：统一文档站计划发布于 https://docs.cbnv.me/anabranch-core/；文档源码仍在本项目维护，中央仓库仅聚合经批准的编译产物。本记录不表示全部产物已完成第三方许可核验或上线。

---

本清单记录事实与许可索引，不增设原有效许可证未规定的条件，也不要求下游沿用相同文件名、分区或自动化工作流；下游载体调整按各自适用许可处理。
