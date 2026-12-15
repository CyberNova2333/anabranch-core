#!/bin/bash
# 从 pinned 的上游源码里**原样**抽出各组件的许可证与版权声明，供打进 AAR
# （META-INF/licenses/）。GPL/AGPL 要求随分发附 License 副本；Apache-2.0、BSD、
# MIT 都要求二进制分发复制版权与许可声明——只有我们自己写的 NOTICES 汇总表
# 不算数，原文必须在。
#
# 用法（与 build-aria2.sh 同一组环境变量，由 workflow 导出）：
#   ARIA2_SRC=... OPENSSL_SRC=... GMP_SRC=... NETTLE_SRC=... TASN1_SRC=... GNUTLS_SRC=... LEANCRYPTO_SRC=... \
#   XML2_SRC=... SQLITE_SRC=... SSH2_SRC=... ZLIB_SRC=... [ARIA2_SLIM=1] \
#   bash aria2/native/collect-licenses.sh <输出目录>
#
# 缺任何一份就失败：宁可发不出去，也不要发出一份少了声明的二进制。
set -euo pipefail

if [ "$#" -lt 1 ] || [ -z "$1" ]; then
    echo "✗ 用法: collect-licenses.sh <输出目录>" >&2
    exit 1
fi
OUT="$1"
case "${ARIA2_SLIM:-}" in
    ""|0|1) ;;
    *) echo "✗ 无效 ARIA2_SLIM=${ARIA2_SLIM}（仅接受空、0 或 1）" >&2; exit 1 ;;
esac
out_norm="$OUT"
while [ "${#out_norm}" -gt 1 ] && [ "${out_norm%/}" != "$out_norm" ]; do
    out_norm="${out_norm%/}"
done
case "$out_norm" in
    ""|/|.|..) echo "✗ 拒绝危险的输出目录：$OUT" >&2; exit 1 ;;
esac
case "$(basename -- "$out_norm")" in
    ""|/|.|..) echo "✗ 拒绝危险的输出目录：$OUT" >&2; exit 1 ;;
esac
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
for v in ARIA2_SRC OPENSSL_SRC GMP_SRC NETTLE_SRC TASN1_SRC GNUTLS_SRC LEANCRYPTO_SRC ZLIB_SRC; do
    [ -d "${!v:-}" ] || { echo "✗ 请设置 $v 指向已解压源码目录" >&2; exit 1; }
done
if [ "${ARIA2_SLIM:-0}" != "1" ]; then
    for v in XML2_SRC SQLITE_SRC SSH2_SRC; do
        [ -d "${!v:-}" ] || { echo "✗ 请设置 $v 指向已解压源码目录（全量构建需要）" >&2; exit 1; }
    done
fi
rm -rf -- "$OUT" && mkdir -p -- "$OUT"

take() { # take <组件目录> <源文件> [目标文件名]
    local comp="$1" src="$2" name="${3:-$(basename "$2")}"
    [ -f "$src" ] || { echo "✗ 缺许可文件：$src" >&2; exit 1; }
    mkdir -p "$OUT/$comp"
    cp "$src" "$OUT/$comp/$name"
}

# 组合体依 AGPLv3 §13 与 GPLv3 兼容组合分发——附 GPLv3、AGPLv3 及附加条款全文
take . "$GMP_SRC/COPYINGv3" GPL-3.0.txt
take . "$ROOT/LICENSE" AGPL-3.0.txt
take . "$ROOT/LICENSE-ADDITIONAL_TERMS-zh-CN.md"
take . "$ROOT/LICENSE-ADDITIONAL_TERMS-en.md"

take aria2   "$ARIA2_SRC/COPYING"                 # GPLv2 文本 + aria2 版权
take aria2   "$ARIA2_SRC/LICENSE.OpenSSL"         # aria2 上游原有 OpenSSL 链接例外声明（原文保留）
take wslay   "$ARIA2_SRC/deps/wslay/COPYING"      # MIT
take OpenSSL "$OPENSSL_SRC/LICENSE.txt"           # Apache-2.0（OpenSSL 3.x，兼容 GPLv3/LGPLv3/AGPLv3）
take GnuTLS  "$GNUTLS_SRC/README.md"
take GnuTLS  "$GNUTLS_SRC/COPYING.LESSERv2"
take libtasn1 "$TASN1_SRC/README.md"
take libtasn1 "$TASN1_SRC/COPYING.LESSERv2"
take leancrypto "$LEANCRYPTO_SRC/LICENSE"
take leancrypto "$LEANCRYPTO_SRC/LICENSE.bsd"
take leancrypto "$LEANCRYPTO_SRC/LICENSE.gplv2"
take nettle  "$NETTLE_SRC/COPYING.LESSERv3"
take nettle  "$NETTLE_SRC/COPYINGv2"
take GMP     "$GMP_SRC/COPYING.LESSERv3"
take GMP     "$GMP_SRC/COPYINGv2"
take zlib    "$ZLIB_SRC/LICENSE"

if [ "${ARIA2_SLIM:-0}" != "1" ]; then
    take libxml2 "$XML2_SRC/Copyright"            # MIT
    take libssh2 "$SSH2_SRC/COPYING"
    take libssh2 "$SSH2_SRC/docs/AUTHORS"
    for license in "$SSH2_SRC"/LICENSES/*.txt; do
        take libssh2/LICENSES "$license"
    done
    # Preserve the named authors and notices for separately licensed source files.
    for source in bcrypt_pbkdf.c cipher-chachapoly.c cipher-chachapoly.h chacha.c chacha.h poly1305.c poly1305.h; do
        printf '\n--- src/%s ---\n' "$source"
        awk '{ print } /SPDX-License-Identifier:/ { seen = 1 } seen && /\*\// { exit }' "$SSH2_SRC/src/$source"
    done > "$OUT/libssh2/UPSTREAM-NOTICES.txt"
    # SQLite 的 autoconf 包不带许可文件：它是公有领域，附 sqlite.org 的声明要点。
    mkdir -p "$OUT/SQLite"
    cat > "$OUT/SQLite/PUBLIC-DOMAIN.txt" <<'TXT'
SQLite (https://sqlite.org/copyright.html)

All of the code and documentation in SQLite has been dedicated to the public
domain by the authors. All code authors, and representatives of the companies
they work for, have signed affidavits dedicating their contributions to the
public domain and originals of those signed affidavits are stored in a firesafe
at the main offices of Hwaci. Anyone is free to copy, modify, publish, use,
compile, sell, or distribute the original SQLite code, either in source code
form or as a compiled binary, for any purpose, commercial or non-commercial,
and by any means.
TXT
fi

{
    echo "anabranch-aria2 · 静态链接组件的许可证与版权声明原文"
    echo "组合体依 AGPLv3 §13 与 GPLv3 兼容组合分发（原 aria2 遵循 GPL-3.0-or-later，本项目胶水与 Java 侧遵循 AGPL-3.0-only）；组件清单与边界见 AAR 根目录的 THIRD-PARTY-NOTICES.md。"
    echo "构建面：$( [ "${ARIA2_SLIM:-0}" = "1" ] && echo '裁剪（无 libxml2/SQLite/libssh2）' || echo '全量' )"
    echo
    ( cd "$OUT" && find . -type f ! -name INDEX.txt | sort | sed 's|^\./||' )
} > "$OUT/INDEX.txt"
echo "✓ 许可文件 $(find "$OUT" -type f ! -name INDEX.txt | wc -l) 份 → $OUT"
