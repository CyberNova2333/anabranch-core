# CONTRIBUTING.md

> 给人看的版本。Agent 的硬约束在 [`AGENTS.md`](AGENTS.md) 与 [`CLAUDE.md`](CLAUDE.md)，
> 三者冲突时：`CLAUDE.md` > `AGENTS.md` > 本文件。

## 一分钟上手

```bash
git clone …/anabranch-core && cd anabranch-core
sh tools/install-hooks.sh        # 只有 Agent 没碰过这份克隆时才需要
sh tools/run-checks.sh           # 编译 + core 边界 + 77 项测试，约 1 分钟
```

日常开发没有依赖下载，`javac` 和 `python3` 就够了——这是刻意的。仓库里的
`build.gradle.kts` 只管打包与发布，开发用不上，见下面「构建系统只管发布」。

## 分支

直接在 `main` 上改。唯一的例外是 `hotfix/*`（`main` 红了、修复需要几轮试错），
修好合回、删掉。

一个维护者的库不需要分支隔离，开分支的成本在这里全是净损失。

## 提交

```
fix(engine): 修正 Range 被忽略时的误判

服务端无视 Range 直接返回 200 时，原来会照单全收——于是文件开头被写进了中间，
下载「成功」但内容是坏的。现在遇到 200 且 start>0 直接抛。

顺带记一句排查过程：一开始怀疑是并发写串了位置，加了每线程独立 FileChannel
也没用；真正的判据是响应码，不是写入路径。

Co-authored-by: Claude <noreply@anthropic.com>
文档: 纯行为修正，README 的描述仍然准确，不影响
```

四个要素，钩子会硬拦前三个：

1. **Conventional 前缀 + 中文标题**（type 见 `AGENTS.md` §1 一）
2. **`Co-authored-by`**：实际执笔的 Agent，完整 `Name <email>`
3. **「文档:」一行**：写明对应文档改动，或明确写不影响
4. **正文写 why**：diff 已经说了 what

作者按**实际执笔的人**记，没有默认值。Agent 永远只做 co-author。

## 代码约定

### core 的四条边界（`tools/check-core-boundaries.py` 会拦）

1. 不引用 `android.*` / `androidx.*`
2. 不引入任何非 `java.*` 的包
3. 不用 `java.util.function` / `stream` / `Optional` / `nio.file` / `time`
   （API 24 之前的 Android 上不存在，脱糖救不了）
4. `Engine` 的实现不许引用调度层（`Downloader` / `Policy` / `SourceSet` / …）

理由都写在那个脚本的开头，改之前先读那一段。

### 注释写「为什么」，不写「是什么」

代码已经说了是什么。值得写进注释的是：

- 这里为什么不用更显然的那个写法；
- 这个常量为什么是这个值（`EMA 的 α=0.3`、`连错三次才拉黑`）；
- 踩过的坑与它的表现形式（「服务端无视 Range 返回 200 时照收会静默损坏」）。

这个库现有的注释密度偏高，是刻意的：下载这类东西的失败模式大多是**静默**的，
读代码的人看不出哪一行在防什么。新代码请保持同样的密度。

### 测试不许 mock 掉网络

真起 `com.sun.net.httpserver`、真传字节。要防的失败模式在 mock 里全都不会发生。

新增行为时，问自己「它坏掉的时候是什么样子」，然后写那个用例——而不是写
「它正常时是什么样子」。

## CI

`.github/workflows/checks.yml` 在 push 到 `main` 时跑，两个 job：

- **编译与测试**：JDK 17 与 21 各跑一遍 `tools/run-checks.sh`，然后**再复跑两轮**
  ——涉及并发与真实超时的用例在负载高的 runner 上最容易露馅，一次绿不能说明不 flaky。
- **提交信息**：只查本次推送新增的提交，与 `pre-push` 同一个语义（历史不翻旧账）。

CI 跑的就是你本地那条命令，没有第二套配置——所以本地绿了 CI 基本不会红，
反过来也一样。

另有两条**只能手动触发**的 workflow：

- `build-core.yml`：构建 / 发版口。默认只把 jar / sources / javadoc / POM 的
  Maven 布局（未签名）塞进 artifact；勾 `release` 才签名、上传 Central、打 tag
  ——发布只来自一个人的一次勾选，没有任何 push/tag 事件能触发它。
  见 docs/RELEASING.md §四。
- `build-aria2.yml`：交叉编译 libaria2 并组装 AAR，见 docs/ARIA2.md §六。

## 构建系统只管发布

这一节原来叫「为什么没有构建系统」，理由是：`javac` 就能编译、库没有任何依赖，
Gradle 的 wrapper、依赖解析、版本对齐一整套在开发循环里全是净成本；等要发
Maven Central 时再加，那时它才付出与成本相称的价值。

**那个时点到了**（2026-09，发布准备），于是加了 `build.gradle.kts`——但边界收得
很紧，原来的理由依然成立：

- Gradle 只管**打包与发布**：jar + sources + javadoc + POM + 签名，坐标
  `io.github.cybernova2333:anabranch-core`（Maven group 与 Java 包名 `io.anabranch` 无绑定关系）。步骤见 [docs/RELEASING.md](docs/RELEASING.md)。
- 开发循环仍然以 `tools/run-checks.sh` 为准，CI 跑的也是它，不是 Gradle。
  `gradle build` 会把三套测试当 JavaExec 再跑一遍（少 core 边界检查那一步），
  可当交叉验证，不是提交门槛。
- 只用 Gradle 核心插件，不引任何第三方构建插件；除 Gradle 发行版本身，
  构建不下载任何东西。
- **刻意不放 wrapper**：那要往仓库里提交一个二进制 jar，而需要 Gradle 的只有
  发布这一个动作、一个人。发布者本机装 Gradle 8+ 即可。

## 发布与许可

- `anabranch-core`：AGPL-3.0-only。
- 将来的 `anabranch-aria2` **必须是独立 artifact**——aria2 是 GPLv2+，静态链接后
  分发二进制有源码提供义务，不能让只用纯 Java 那条路的人被动继承。

## 一件请注意的事

这个库是独立实现。设计经验来自早先在另一个项目里的实践，但代码是重写的。
**不要从任何其他仓库复制代码进来**，也不要在注释、文档或提交信息里写那个项目的
名字——只说「早先踩过的坑」这类角色描述就够了。

理由是读代码的人要的信息一点没少：他要知道的是「这个常量是拿真实故障换来的」，
出处叫什么对他没有增量；而写上去之后，这个仓库就替别处做了它自己没做的宣告。

## 贡献许可与附加条款约定 / Contribution Licensing & Additional Terms

依据 `LICENSE-ADDITIONAL_TERMS-zh-CN.md`（v1.6.7-r4）第 1.7—1.9 款，向本项目提交拉取请求（PR）、补丁或其他贡献时，你须确认对所提交内容享有合法授权权利并同意按对应基础许可证（第一方原创代码为 [GNU AGPLv3](LICENSE)）提供。如你希望将个人享有版权的贡献纳入 [`LICENSE-ADDITIONAL_TERMS-zh-CN.md`](LICENSE-ADDITIONAL_TERMS-zh-CN.md)（英文参考：[`LICENSE-ADDITIONAL_TERMS-en.md`](LICENSE-ADDITIONAL_TERMS-en.md)，实施指南：[`IMPLEMENTATION-GUIDE.zh-en.md`](IMPLEMENTATION-GUIDE.zh-en.md)）适用范围，请在 PR 说明或可核实记录中**分别明确声明**对附加要求以及对第 9.5–9.6 款有条件附加许可的授权范围；未作明确声明的贡献将如实记为 `[附加条款：未发表意见]` 并按原适用基础许可证处理。引入第三方组件或附带独立图标、美术、字体资产的，须按 [`ASSETS_LICENSES.md`](ASSETS_LICENSES.md) 如实登记来源、原始作者与有效许可原文。既有上游或第三方多许可组件（如内核 GPLv2、上游 MIT / Apache-2.0 / GPL-2.0-or-later 代码）保留其各自原有许可。

Pursuant to Sections 1.7–1.9 of [`LICENSE-ADDITIONAL_TERMS-zh-CN.md`](LICENSE-ADDITIONAL_TERMS-zh-CN.md) (v1.6.7-r4; English reference: [`LICENSE-ADDITIONAL_TERMS-en.md`](LICENSE-ADDITIONAL_TERMS-en.md); implementation guide: [`IMPLEMENTATION-GUIDE.zh-en.md`](IMPLEMENTATION-GUIDE.zh-en.md)), submitting a pull request, patch, or other contribution confirms that you hold the requisite rights to license your submission under the applicable base license ([GNU AGPLv3](LICENSE) for first-party code). Express authorization for the Additional Requirements and for the conditional additional permission in Sections 9.5–9.6 is verified separately: please state your covered materials and consent scope explicitly in the PR or a verifiable record; submissions without an express verifiable statement are recorded as `[Additional terms: No recorded position]` and remain governed by their base license. Any third-party components or standalone artwork, fonts, or icons must be truthfully documented in [`ASSETS_LICENSES.md`](ASSETS_LICENSES.md). Pre-existing upstream or third-party components retain their respective original licenses.

## 文档独立授权 / Separate documentation license

对于拟纳入官方文档站的原创文档贡献，贡献者应确认拥有相应许可权限，并在保留原有许可的同时，明确另行授予 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 许可。请在 PR 的文档授权项或其他可核实记录中列明授权材料及范围；未取得明确授权的贡献不得被标为已授权或纳入该 CC BY-SA 文档发布范围。对第三方材料，应说明来源、原始许可及可公开发布的依据。该确认不构成版权转让，不自动覆盖程序代码、代码示例、第三方材料或独立资产，也不等同于对 AGPL 附加要求或附加许可的同意。

For original documentation contributions intended for the official documentation site, contributors must hold the requisite rights and expressly grant a separate [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) license while retaining existing grants. Identify the materials and scope in the PR documentation-license confirmation or another verifiable record. Materials without such authorization must not be marked as authorized or included in the CC BY-SA publication scope. Identify third-party sources, licenses and publication rights. This is not a copyright assignment, does not extend to software code, code examples, third-party materials or standalone assets, and is not consent to the AGPL additional requirements or additional permission.

文档源码仅在本项目维护；统一文档仓库仅接收经核验的构建产物。发现文档问题，请向本项目提交修复，不直接修改中央站点生成文件。

Maintain documentation at its source in this project; the central documentation repository receives verified build artifacts only. Submit corrections here, not as edits to generated central pages.

<!-- repo-maintenance:begin -->
## 提交与核验 / Commits and verification

先阅读 [Agent 操作约束](AGENTS.md)、[项目指南](repo-docs/README.md) 和 [安全说明](SECURITY.md)。项目自己的兼容性、测试、署名与签名要求继续适用。

Use the project instructions, living guide and security policy before changing code. Existing compatibility, testing, attribution and signing requirements remain authoritative.

提交标题采用 `type(scope): 描述`，`scope` 可省略；允许 `feat`、`fix`、`docs`、`style`、`refactor`、`perf`、`test`、`build`、`ci`、`chore`、`revert`、`data`。标题不超过 100 个字符；仓库规定中文或更严格的类型集合时，遵守该仓库要求。正文解释原因、影响、实际验证结果和文档影响。一条提交对应一个可审阅的主题，签名和参与者尾注按真实身份填写。

Use Conventional Commits, with an optional scope and a subject of at most 100 characters. Follow stricter repository rules, including Chinese subjects where required. Explain the reason, effect, actual verification and documentation impact in the body. Attribute the real participants and retain the configured signing identity.

```sh
python tools/repo_maintenance_guard.py install
python tools/repo_maintenance_guard.py status
python tools/repo_maintenance_guard.py pre-commit
```

安装只修改当前克隆的 Git 配置。已有钩子会继续执行；新克隆需要重新安装。提交模板位于 `.gitmessage.txt`，已有自定义模板不会被覆盖。Git 钩子需要 Python 3.10+，不可完成检查时阻止本次操作并说明原因。项目自身的构建与测试命令见 README 和指南，安全扫描通过不代表业务测试通过。

Installation changes only this clone's Git configuration. Existing hooks continue to run. Install again in each fresh clone; an existing commit template is retained. Python 3.10+ is required. A failed security check stops the operation. Run the build and tests documented by this repository; passing the security scan does not establish application correctness.

历史信息整理仅用于维护者明确授权的场景。改写会改变提交编号；保持作者、提交者、日期、文件树与父图关系，保留原始引用和映射，并重新验证签名。发布改写后的历史需要独立核对远端引用与协作者状态。

Rewriting history requires an explicit maintenance request. Preserve identities, dates, trees, graph relationships and recovery references, then verify new signatures. Review remote state and collaborator impact separately before publishing rewritten history.
<!-- repo-maintenance:end -->
