// SPDX-License-Identifier: Apache-2.0
// This file is part of Anabranch Core and is licensed under Apache-2.0 (see LICENSE and NOTICE).
package io.anabranch;

/** 取消信号。与进度回调分开——只想看进度的调用方不该被迫实现取消。 */
public interface Cancellation {
    boolean isCancelled();
    Cancellation NONE = () -> false;
}
