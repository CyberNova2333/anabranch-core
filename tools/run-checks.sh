#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# This file is part of Anabranch Core and is licensed under GNU AGPLv3 with Additional Terms (see LICENSE and LICENSE-ADDITIONAL_TERMS-zh-CN.md; ref: LICENSE-ADDITIONAL_TERMS-en.md).
# 提交前跑这一条就够了：编译 → core 边界 → 两套测试。
#
# 「javac 过了」不等于「能提交」——这个库的正确性几乎全在测试里，而测试是真起
# 本地 HTTP 服务器真下文件的，编译器一点忙都帮不上。
set -e
cd "$(git rev-parse --show-toplevel)"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT

echo "── core 按 Java 8 编译 ──"
# 这条比任何静态检查都强：minSdk 21 的实际含义就是「core 的字节码必须是 Java 8
# 能吃下的」。--release 8 会连**类库**一起限制住（不只是语法），所以误用
# java.util.function 这类 API 24+ 才有的东西会在这里当场编译失败。
# tools/check-core-boundaries.py 仍然有用——它管的是 android.*、第三方依赖与分层，
# 那三条 --release 看不见。
javac --release 8 -nowarn -d "$out/core8" src/io/anabranch/*.java

echo "── aria2 骨架按 Java 8 编译 ──"
# 独立 artifact，但 minSdk 21 的约束一条不少；不接进 Gradle（不进 core jar）。
javac --release 8 -nowarn -d "$out/aria2j8" -cp "$out/core8" aria2/src/io/anabranch/aria2/*.java

echo "── 编译（含测试）──"
javac -nowarn -d "$out" src/io/anabranch/*.java aria2/src/io/anabranch/aria2/*.java \
    test/*.java aria2/test/*.java

echo "── core 边界 ──"
python3 tools/check-core-boundaries.py

echo "── 测试 ──"
java -Dstdout.encoding=UTF-8 -cp "$out" SingleSourceTest
java -Dstdout.encoding=UTF-8 -cp "$out" MultiSourceTest
java -Dstdout.encoding=UTF-8 -cp "$out" ThrottleTest
java -Dstdout.encoding=UTF-8 -cp "$out" Aria2FailoverTest

echo "── 全部通过 ──"

# The web replay exercises the original policies and verifies its complete publication boundary.
node --check demo/replay.js
python3 tools/test_public_demo.py
