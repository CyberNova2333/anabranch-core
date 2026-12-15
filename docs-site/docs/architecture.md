---
repoGuideSource: repo-docs/walkthroughs/one-real-run.md
---

# 架构全景与一次真实运行

Anabranch Core 采用严格的单向分层架构：上层编排与状态持久化通过接口驱动下层纯传输引擎，绝不允许引擎反向依赖调度状态；可选原生 `aria2` 后端作为独立制品复用请求、回调与源集合模型，但不进核心包。

```text
  调用方 (JVM / Android minSdk 21)
     │
     ├─► 纯 Java 路径 (io.anabranch.*) ───────────────────────────────────────┐
     │     Downloader ─┬─► SourceSet + Policy + Stats (EMA 选源 / 熔断 / 退避) │
     │                 ├─► ResumeState (.part / .meta v2) + Integrity (SHA-256)│
     │                 └─► Engine (HttpEngine) ──► 闭区间 Range 写入 + RateLimiter
     │                                                                        │
     └─► 可选原生路径 (io.anabranch.aria2.*，独立 GPL-3.0-or-later AAR)       │
           Aria2Downloader ─► FileBackendSelector (dead-man's switch)         │
                           └─► Aria2Native (runOnce) ──► libaria2 .so ────────┘
```

## 交互式架构图

下面嵌入交互式架构图 [`/diagrams/anabranch-architecture.html`](/diagrams/anabranch-architecture.html)（由 `docs-site/diagrams/architecture.json` 维护，通过 `docs-site/scripts/render-architecture.py` 生成），展示核心分块下载、重试决策、续传状态与可选 `aria2` 独立 API 的调用边界：

<DiagramFrame
  src="/diagrams/anabranch-architecture.html"
  title="Anabranch Core 多源分块调度与独立 aria2 交互架构图"
  aspect="710 / 448"
  new-tab-label="在新窗口全屏打开 ↗"
/>

## 一次真实运行全流程（同步自 `repo-docs/`）

以下流程直接引用自仓库唯一源码指南 [`repo-docs/walkthroughs/one-real-run.md`](https://github.com/CyberNova2333/anabranch-core/blob/main/repo-docs/walkthroughs/one-real-run.md)，站内仓库路径自动解析为对应源码定位标注：

<!--@include: ../../repo-docs/walkthroughs/one-real-run.md{2,}-->
