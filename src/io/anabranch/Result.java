// SPDX-License-Identifier: AGPL-3.0-only
// This file is part of Anabranch Core and is licensed under GNU AGPLv3 with Additional Terms (see LICENSE and LICENSE-ADDITIONAL_TERMS-zh-CN.md; ref: LICENSE-ADDITIONAL_TERMS-en.md).
package io.anabranch;

/** 下载结果。 */
public final class Result {
    public final long totalBytes;
    public final String etag;
    /** 是否每一块都按 {@link Integrity} 逐块校验过。 */
    public final boolean chunkVerified;
    /** 本次成功完成的块字节数；不含既有续传块及失败尝试/校验失败的重传开销，不是网络流量计数。 */
    public final long transferredBytes;

    public Result(long totalBytes, String etag, boolean chunkVerified, long transferred) {
        this.totalBytes = totalBytes;
        this.etag = etag == null ? "" : etag;
        this.chunkVerified = chunkVerified;
        this.transferredBytes = transferred;
    }

    @Override public String toString() {
        return "Result{total=" + totalBytes + ", verified=" + chunkVerified
                + ", transferred=" + transferredBytes + "}";
    }
}
