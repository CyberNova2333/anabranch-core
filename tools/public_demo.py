#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Anabranch Core: see LICENSE and both LICENSE-ADDITIONAL_TERMS texts.
"""Build and verify a complete, dependency-free policy replay publication."""
from __future__ import annotations
import argparse
import base64
import hashlib
import html
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "CyberNova2333/anabranch-core"
ORIGIN = "https://anabranch-core.cbnv.me"
DOCS = "https://docs.cbnv.me/anabranch-core/"
CORE = ["Source.java", "Stats.java", "ChunkRef.java", "Policy.java"]
LICENSES = ["LICENSE", "LICENSE-ADDITIONAL_TERMS-zh-CN.md", "LICENSE-ADDITIONAL_TERMS-en.md", "ASSETS_LICENSES.md", "IMPLEMENTATION-GUIDE.zh-en.md"]
STATIC = ["replay.js", "replay.css", "mark.svg"]
SOURCE_INPUTS = ["demo/PolicyReplay.java", "demo/page.html", "demo/replay.js", "demo/replay.css", "demo/mark.svg",
                 "tools/public_demo.py", "tools/test_public_demo.py"] + ["src/io/anabranch/" + p for p in CORE] + LICENSES
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'; frame-src 'none'"
NOT_FOUND_PAGE = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found</title><h1>Page not found / 未找到页面</h1><p><a href="/">策略回放 / Policy replay</a></p><p><a href="' + DOCS + '">文档 / Documentation</a></p></html>\n'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(data: object) -> bytes:
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def git(*args: str) -> str:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def doc_routes() -> dict[str, str]:
    routes = {}
    for directory in ["docs", "api-reference", "en/docs", "en/api-reference"]:
        for p in sorted((ROOT / "docs-site" / directory).rglob("*.md")):
            rel = p.relative_to(ROOT / "docs-site").as_posix()[:-3]
            if rel.endswith("/index"):
                route = rel[:-5]
                routes[rel + ".html"] = DOCS + route
            else:
                routes[rel + ".html"] = DOCS + rel
                routes[rel + "/index.html"] = DOCS + rel
    for p in sorted((ROOT / "docs-site/public/diagrams").glob("*.html")):
        rel = p.relative_to(ROOT / "docs-site/public").as_posix()
        routes[rel] = DOCS + rel
    if not routes:
        raise ValueError("No known documentation routes")
    return routes


def redirect(target: str, lang: str) -> str:
    # The fixed target controls origin/path. Original query/hash are data only.
    script = "const target=new URL(" + json.dumps(target) + ");target.search=location.search;target.hash=location.hash;document.getElementById('continue').href=target.href;location.replace(target.href);"
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    title = "文档已迁移" if lang == "zh" else "Documentation has moved"
    label = "继续阅读此页" if lang == "zh" else "Continue to this page"
    note = "停用 JavaScript 时，请通过链接继续；查询参数与锚点不会自动携带。" if lang == "zh" else "With JavaScript disabled, continue using the link; query parameters and fragments are not automatically carried over."
    return f"""<!doctype html>
<html lang="{'zh-CN' if lang == 'zh' else 'en'}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{digest}'; base-uri 'none'; form-action 'none'">
<link rel="canonical" href="{html.escape(target, quote=True)}"><title>{title}</title></head>
<body><h1>{title}</h1><p><a id="continue" href="{html.escape(target, quote=True)}">{label}</a></p>
<noscript><p>{note}</p></noscript><script>{script}</script></body></html>
"""


def trace_bytes() -> bytes:
    with tempfile.TemporaryDirectory(prefix="anabranch-java-replay-") as tmp:
        sources = [str(ROOT / "src/io/anabranch" / p) for p in CORE] + [str(ROOT / "demo/PolicyReplay.java")]
        subprocess.run(["javac", "--release", "8", "-encoding", "UTF-8", "-nowarn", "-d", tmp, *sources], check=True, timeout=60)
        data = subprocess.check_output(["java", "-Dfile.encoding=UTF-8", "-cp", tmp, "PolicyReplay"], timeout=20)
    parsed = json.loads(data)
    validate_trace(parsed)
    return json_bytes(parsed)


def validate_trace(data: dict) -> None:
    if data.get("schemaVersion") != 1 or data.get("execution") != "build-time-java-policy" or data.get("transferPerformed") is not False:
        raise ValueError("Invalid trace execution boundary")
    scenarios = data.get("scenarios", [])
    if [s.get("id") for s in scenarios] != ["cold-start", "sample-speed", "failure-decisions"]:
        raise ValueError("Unexpected scenarios")
    for scenario in scenarios:
        if set(scenario["runs"]) != {"fastestFirst", "weighted"}:
            raise ValueError("Unexpected policy")
        for frames in scenario["runs"].values():
            if len(frames) != (4 if scenario["id"] == "failure-decisions" else 6):
                raise ValueError("Unexpected frame count")
            for frame in frames:
                if [s["id"] for s in frame["inputs"]] != ["A", "B", "C"]:
                    raise ValueError("Invalid input snapshot")
                if frame["output"].get("source") not in {"A", "B", "C"}:
                    raise ValueError("Invalid result")
                if frame["operation"] == "failure" and frame["output"].get("decision") not in {"RETRY_SAME", "SWITCH_SOURCE", "DISABLE_SOURCE"}:
                    raise ValueError("Invalid failure decision")


def identity(publication: bool) -> dict:
    commit = git("rev-parse", "HEAD")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Invalid source commit")
    dirty = bool(git("status", "--porcelain=v1", "--untracked-files=all"))
    result = {"schemaVersion": 1, "repository": REPOSITORY, "sourceCommit": commit,
              "sourceTree": git("rev-parse", "HEAD^{tree}"),
              "sourceUrl": f"https://github.com/{REPOSITORY}/tree/{commit}",
              "buildMode": "publication" if publication else "local-preview",
              "sourceClean": not dirty, "execution": "build-time-java-policy",
              "runtime": "static-record-replay", "transferPerformed": False,
              "tlsTested": False, "downloadTested": False, "throughputMeasured": False,
              "canonicalUrl": ORIGIN + "/", "license": "AGPL-3.0-only",
              "additionalTerms": ["licenses/LICENSE-ADDITIONAL_TERMS-zh-CN.md", "licenses/LICENSE-ADDITIONAL_TERMS-en.md"]}
    if publication:
        required = {"GITHUB_REPOSITORY": REPOSITORY, "GITHUB_REF": "refs/heads/main", "GITHUB_SHA": commit,
                    "GITHUB_EVENT_NAME": "workflow_dispatch"}
        if dirty or any(os.environ.get(k) != v for k, v in required.items()):
            raise ValueError("Publication requires a clean exact main workflow checkout")
        run, attempt = os.environ.get("GITHUB_RUN_ID", ""), os.environ.get("GITHUB_RUN_ATTEMPT", "")
        if not re.fullmatch(r"[1-9][0-9]*", run) or not re.fullmatch(r"[1-9][0-9]*", attempt):
            raise ValueError("Missing workflow run identity")
        result["workflow"] = {"runId": run, "attempt": attempt,
                              "url": f"https://github.com/{REPOSITORY}/actions/runs/{run}"}
    result["sourceInputs"] = [{"path": p, "sha256": sha((ROOT / p).read_bytes()), "bytes": (ROOT / p).stat().st_size}
                              for p in sorted(SOURCE_INPUTS)]
    return result


def write(out: Path, rel: str, data: bytes | str) -> None:
    target = out / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as f:
        f.write(data.encode() if isinstance(data, str) else data)


def render_page(lang: str, receipt: dict) -> str:
    page = (ROOT / "demo/page.html").read_text()
    text = COPY[lang]
    tokens = {**text, "LANG": "zh-CN" if lang == "zh" else "en",
              "CSP": CSP, "TRACE_SHA": receipt["traceSha256"], "SOURCE_URL": receipt["sourceUrl"],
              "OTHER_LANG_CODE": "zh-CN" if lang == "en" else "en",
              "SOURCE_SHORT": receipt["sourceCommit"][:12],
              "CANONICAL": ORIGIN + ("/en/" if lang == "en" else "/")}
    for key, value in tokens.items():
        page = page.replace("@@" + key + "@@", html.escape(str(value), quote=True))
    if re.search(r"@@[A-Z_]+@@", page):
        raise ValueError("Unexpanded template token")
    return page


def build(out: Path, publication: bool = False) -> dict:
    out = out.resolve()
    if out.exists() or ROOT == out or ROOT in out.parents:
        raise ValueError("Output must be a new directory outside the source tree")
    receipt = identity(publication)
    trace = trace_bytes()
    receipt["traceSha256"] = sha(trace)
    receipt["traceBytes"] = len(trace)
    out.mkdir(parents=True)
    for name in STATIC:
        write(out, "assets/" + name, (ROOT / "demo" / name).read_bytes())
    write(out, "traces.json", trace)
    write(out, "demo-info.json", json_bytes(receipt))
    for name in LICENSES:
        write(out, "licenses/" + name, (ROOT / name).read_bytes())
    for name in CORE:
        write(out, "source/" + name, (ROOT / "src/io/anabranch" / name).read_bytes())
    write(out, "source/PolicyReplay.java", (ROOT / "demo/PolicyReplay.java").read_bytes())
    write(out, "CNAME", "anabranch-core.cbnv.me\n")
    write(out, ".nojekyll", "")
    for lang, rel in [("zh", "index.html"), ("en", "en/index.html")]:
        write(out, rel, render_page(lang, receipt))
    for rel, target in doc_routes().items():
        write(out, rel, redirect(target, "en" if rel.startswith("en/") else "zh"))
    write(out, "404.html", NOT_FOUND_PAGE)
    files = [{"path": p.relative_to(out).as_posix(), "sha256": sha(p.read_bytes()), "bytes": p.stat().st_size}
             for p in sorted(out.rglob("*")) if p.is_file()]
    manifest = {"schemaVersion": 1, "repository": REPOSITORY, "sourceCommit": receipt["sourceCommit"],
                "sourceTree": receipt["sourceTree"], "buildMode": receipt["buildMode"], "files": files}
    write(out, "publication-files.json", json_bytes(manifest))
    verify(out, receipt["sourceCommit"], require_publication=publication)
    return {"sourceCommit": receipt["sourceCommit"], "buildMode": receipt["buildMode"], "files": len(files) + 1,
            "traceSha256": receipt["traceSha256"], "output": str(out)}


def expected_files() -> set[str]:
    return {"index.html", "en/index.html", "404.html", "CNAME", ".nojekyll", "traces.json", "demo-info.json",
            "publication-files.json", "source/PolicyReplay.java"} | {"assets/" + p for p in STATIC} | \
           {"licenses/" + p for p in LICENSES} | {"source/" + p for p in CORE} | set(doc_routes())


def verify(out: Path, source_commit: str, require_publication: bool = False) -> dict:
    if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise ValueError("Exact source SHA required")
    entries = list(out.rglob("*"))
    if any(p.is_symlink() for p in entries):
        raise ValueError("Symbolic links are forbidden")
    actual = {p.relative_to(out).as_posix() for p in entries if p.is_file()}
    if actual != expected_files():
        raise ValueError("Publication file allowlist mismatch")
    manifest = json.loads((out / "publication-files.json").read_bytes())
    receipt = json.loads((out / "demo-info.json").read_bytes())
    for data in [manifest, receipt]:
        if data["schemaVersion"] != 1 or data["sourceCommit"] != source_commit or data["repository"] != REPOSITORY:
            raise ValueError("Source identity mismatch")
    if manifest["sourceTree"] != receipt["sourceTree"] or manifest["buildMode"] != receipt["buildMode"]:
        raise ValueError("Receipt identity mismatch")
    if receipt["sourceTree"] != git("rev-parse", source_commit + "^{tree}"):
        raise ValueError("Source tree mismatch")
    if (receipt["sourceUrl"] != f"https://github.com/{REPOSITORY}/tree/{source_commit}" or
        receipt["canonicalUrl"] != ORIGIN + "/" or receipt["license"] != "AGPL-3.0-only" or
        receipt["additionalTerms"] != ["licenses/LICENSE-ADDITIONAL_TERMS-zh-CN.md", "licenses/LICENSE-ADDITIONAL_TERMS-en.md"]):
        raise ValueError("Source or license declaration mismatch")

    if require_publication and (receipt["buildMode"] != "publication" or receipt["sourceClean"] is not True):
        raise ValueError("Not a publication build")
    if receipt["buildMode"] == "publication":
        workflow = receipt.get("workflow", {})
        if not re.fullmatch(r"[1-9][0-9]*", workflow.get("runId", "")) or not re.fullmatch(r"[1-9][0-9]*", workflow.get("attempt", "")):
            raise ValueError("Missing publication run")
        if workflow.get("url") != f"https://github.com/{REPOSITORY}/actions/runs/{workflow['runId']}":
            raise ValueError("Invalid publication run URL")
    indexed = set()
    for entry in manifest["files"]:
        rel = entry["path"]
        if rel not in actual or rel == "publication-files.json" or rel in indexed:
            raise ValueError("Invalid or duplicate manifest path")
        indexed.add(rel)
        data = (out / rel).read_bytes()
        if entry["bytes"] != len(data) or entry["sha256"] != sha(data):
            raise ValueError("Publication bytes mismatch: " + rel)
    if indexed != actual - {"publication-files.json"}:
        raise ValueError("Incomplete manifest")
    trace = (out / "traces.json").read_bytes()
    if len(trace) != receipt["traceBytes"] or sha(trace) != receipt["traceSha256"]:
        raise ValueError("Trace identity mismatch")
    validate_trace(json.loads(trace))
    if any(receipt[k] is not False for k in ["transferPerformed", "tlsTested", "downloadTested", "throughputMeasured"]):
        raise ValueError("False execution claim")
    if receipt["execution"] != "build-time-java-policy" or receipt["runtime"] != "static-record-replay":
        raise ValueError("Wrong execution boundary")
    for name in LICENSES:
        if (out / "licenses" / name).read_bytes() != (ROOT / name).read_bytes():
            raise ValueError("License bytes changed")
    inputs = receipt["sourceInputs"]
    expected = [{"path": p, "sha256": sha((ROOT / p).read_bytes()), "bytes": (ROOT / p).stat().st_size} for p in sorted(SOURCE_INPUTS)]
    if inputs != expected:
        raise ValueError("Source input fingerprint mismatch")
    for rel, target in doc_routes().items():
        if (out / rel).read_text() != redirect(target, "en" if rel.startswith("en/") else "zh"):
            raise ValueError("Documentation route mismatch")
    for rel, expected in [("CNAME", b"anabranch-core.cbnv.me\n"), (".nojekyll", b""), ("404.html", NOT_FOUND_PAGE.encode())]:
        if (out / rel).read_bytes() != expected:
            raise ValueError("Fixed publication bytes mismatch: " + rel)
    copies = [("assets/" + name, ROOT / "demo" / name) for name in STATIC]
    copies += [("source/" + name, ROOT / "src/io/anabranch" / name) for name in CORE]
    copies += [("source/PolicyReplay.java", ROOT / "demo/PolicyReplay.java")]
    for rel, source in copies:
        if (out / rel).read_bytes() != source.read_bytes():
            raise ValueError("Publication does not match source: " + rel)
    for lang, rel in [("zh", "index.html"), ("en", "en/index.html")]:
        if (out / rel).read_text() != render_page(lang, receipt):
            raise ValueError("Publication template mismatch: " + rel)
    if trace != trace_bytes():
        raise ValueError("Trace does not match actual Java output")
    return {"ok": True, "sourceCommit": source_commit, "files": len(actual)}


COPY = {
    "zh": {
        "TITLE": "Anabranch Core · 多源策略回放", "DESCRIPTION": "查看真实 Java 策略如何在固定样例中选择镜像和处理失败。",
        "TAGLINE": "多源策略回放", "INTRO": "下一块，交给哪条镜像？", "LEDE": "选一组固定输入，沿着真实 Java 策略的结果逐步查看。",
        "BOUNDARY": "Java 在构建时执行；当前页面只回放记录。没有实际下载、TLS 测试或吞吐测速。",
        "DOCS_URL": DOCS, "DOCS_LABEL": "完整文档", "OTHER_LANG_URL": "/en/", "OTHER_LANG_LABEL": "English",
        "SCENE_LABEL": "输入场景", "POLICY_LABEL": "策略", "FAST_LABEL": "速度优先", "WEIGHT_LABEL": "加权轮询",
        "SCENE_NOTE": "输入为原创固定样例。切换场景或策略会回到第一步。",
        "PLAY": "播放", "NEXT": "下一步", "PREV": "上一步", "RESET": "重置", "STEP_LABEL": "回放位置",
        "INPUT_TITLE": "传给策略的输入", "INPUT_NOTE": "EMA 是样例速度历史；在途数是样例占用。",
        "SOURCE": "镜像", "WEIGHT": "权重", "EMA": "EMA (MiB/s)", "FLIGHT": "在途", "FAILURES": "连续失败", "CANDIDATE": "候选",
        "RESULT_TITLE": "Java 返回结果", "LOADING": "正在载入并校验固定轨迹…", "TIMELINE_TITLE": "此场景的完整轨迹",
        "SOURCE_TITLE": "可以核对的来源", "SOURCE_TEXT": "数据由仓库原有 Policy.fastestFirst()、Policy.weighted() 和 onFailure() 生成。浏览器没有重写选源算法。",
        "TRACE_LABEL": "完整输入与结果 JSON", "POLICY_SOURCE_LABEL": "实际 Policy.java", "FIXTURE_LABEL": "Java 样例生成器",
        "RECEIPT_LABEL": "源码与构建回执", "MANIFEST_LABEL": "完整文件摘要", "NOJS_TITLE": "无需 JavaScript 也能核对来源",
        "NOJS_TEXT": "交互回放需要 JavaScript。你仍可直接阅读固定轨迹 JSON、Java 源码和许可。冷启动样例的速度优先结果依次为 A、B、A、A、B、C；加权轮询为 A、A、A、B、B、C。",
        "LICENSE_TITLE": "许可与范围", "LICENSE_TEXT": "原创软件与样例沿用 AGPL-3.0-only 及本项目附加条款。站点不包含 aria2 二进制、第三方脚本或下载服务。",
        "LICENSE_LABEL": "AGPL 完整文本", "TERMS_ZH": "附加条款（中文）", "TERMS_EN": "附加条款（英文参考）", "ASSETS_LABEL": "署名与许可清单",
        "SOURCE_LINK_LABEL": "对应公开源码", "FOOTER": "CyberNova · Anabranch Core"
    },
    "en": {
        "TITLE": "Anabranch Core · Source selection replay", "DESCRIPTION": "Inspect how real Java policies select mirrors and handle failures in fixed samples.",
        "TAGLINE": "Source selection replay", "INTRO": "Which mirror gets the next chunk?", "LEDE": "Choose a fixed input set and step through results from the real Java policies.",
        "BOUNDARY": "Java ran at build time. This page replays records; it performs no download, TLS test, or throughput measurement.",
        "DOCS_URL": DOCS + "en/", "DOCS_LABEL": "Full documentation", "OTHER_LANG_URL": "/", "OTHER_LANG_LABEL": "简体中文",
        "SCENE_LABEL": "Input scenario", "POLICY_LABEL": "Policy", "FAST_LABEL": "Fastest first", "WEIGHT_LABEL": "Weighted rotation",
        "SCENE_NOTE": "Inputs are original fixed samples. Changing the scenario or policy returns to step one.",
        "PLAY": "Play", "NEXT": "Next", "PREV": "Previous", "RESET": "Reset", "STEP_LABEL": "Replay position",
        "INPUT_TITLE": "Inputs passed to the policy", "INPUT_NOTE": "EMA is sample speed history; in-flight counts are sample occupancy.",
        "SOURCE": "Mirror", "WEIGHT": "Weight", "EMA": "EMA (MiB/s)", "FLIGHT": "In flight", "FAILURES": "Failures", "CANDIDATE": "Candidate",
        "RESULT_TITLE": "Result returned by Java", "LOADING": "Loading and checking the fixed trace…", "TIMELINE_TITLE": "Complete scenario trace",
        "SOURCE_TITLE": "Inspect the source", "SOURCE_TEXT": "Data comes from the repository's existing Policy.fastestFirst(), Policy.weighted(), and onFailure(). The browser does not reimplement selection.",
        "TRACE_LABEL": "Complete inputs and results JSON", "POLICY_SOURCE_LABEL": "Actual Policy.java", "FIXTURE_LABEL": "Java fixture generator",
        "RECEIPT_LABEL": "Source and build receipt", "MANIFEST_LABEL": "Complete file digests", "NOJS_TITLE": "Inspectable without JavaScript",
        "NOJS_TEXT": "Interactive replay needs JavaScript. You can still read the fixed trace JSON, Java source, and licenses. Cold-start fastest-first results are A, B, A, A, B, C; weighted rotation returns A, A, A, B, B, C.",
        "LICENSE_TITLE": "License and scope", "LICENSE_TEXT": "Original software and samples retain AGPL-3.0-only and the project's additional terms. This site contains no aria2 binaries, third-party scripts, or download service.",
        "LICENSE_LABEL": "Full AGPL text", "TERMS_ZH": "Additional terms (Chinese)", "TERMS_EN": "Additional terms (English reference)", "ASSETS_LABEL": "Attribution and license inventory",
        "SOURCE_LINK_LABEL": "Corresponding public source", "FOOTER": "CyberNova · Anabranch Core"
    }
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", type=Path, required=True)
    b.add_argument("--publication", action="store_true")
    v = sub.add_parser("verify")
    v.add_argument("--out", type=Path, required=True)
    v.add_argument("--source-sha", required=True)
    v.add_argument("--publication", action="store_true")
    args = parser.parse_args()
    result = build(args.out, args.publication) if args.action == "build" else verify(args.out, args.source_sha, args.publication)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
