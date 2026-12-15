# Public API & Extension Contracts

This page summarizes public contracts in `io.anabranch`, hard rules for custom extensions, and key semantic differences when opting into `io.anabranch.aria2.Aria2Downloader`.

## Public Core Contracts (`io.anabranch`)

| Type | Key Members | Contract Guarantee |
| --- | --- | --- |
| `Downloader` | `download(Request, SourceSet, Listener, Cancellation)`<br>`download(Request, String url, Listener, Cancellation)`<br>`probeAll(String key, SourceSet, Cancellation)` | Thread-safe reusable coordinator; resets per-source runtime disable flags on every `download()` |
| `Request` | `key`, `target`, `integrity`, `chunks`, `allowResume`, `Request.of(...)` | `chunks <= 0` falls back to builder default; `Request.of` omits digests and sets `allowResume=true` |
| `Result` | `totalBytes`, `etag`, `chunkVerified`, `transferredBytes` | `etag` defaults to `""` (never null); `transferredBytes` sums blocks successfully completed in this call, excluding previously resumed blocks and bytes spent on failed attempts or checksum retries; it is not a network-traffic counter |
| `Source` | `id`, `weight` (`>=1`), `maxChunks`, `enabled`, `Resolver` | Callers guarantee mirrors serve identical bytes; note `maxChunks` is currently metadata only |
| `SourceSet` | `SourceSet(List<Source>, Policy)` / `SourceSet.single(url)` | Defaults to `Policy.fastestFirst()`; holds EMA and failure `Stats` |
| `Integrity` | `chunkSize`, `chunkHashes[]`, `wholeSha256`, `wholeOnly(...)` | Lowercase hex SHA-256 strings; when `chunkHashes` exist, downloader unit size aligns to `chunkSize` |
| `ProbeReport` | `ok`, `failed`, `sizesAgree`, `size`, `etagsAgree`, `anyUsable()` | `etagsAgree == false` is advisory and does not block cross-source resume |
| `Listener` | `onTotal`, `onProgress`, `onSpeed(double bytesPerSec)`, `onChunkDone`, `onChunkVerifyFailed`, `onSourceSwitch` | Default methods are no-op (`Listener.NONE`); speed is strictly **bytes/sec** |
| `Cancellation` | `boolean isCancelled()` / `Cancellation.NONE` | Rate-limit and backoff waits poll about every 50ms. Built-in `HttpEngine` checks before each blocking read; stalled reads do not guarantee a 50ms response. Default connect/read timeouts are 15/30 seconds and also constrain probing |

## Extension Contracts: `Engine`, `Policy`, `Source.Resolver`

- **Custom `Engine`** (e.g., OkHttp): Implement `probe(url, cancel)` (`HEAD` with `GET Range: bytes=0-0` fallback) and `fetchRange(url, start, endInclusive, out, listener, cancel)`. Must reject HTTP `200` when `start > 0`, throw if written byte count differs from `endInclusive - start + 1`, poll `Cancellation`, and obey `tools/check-core-boundaries.py` (no `android.*`, zero third-party deps inside `src/io/anabranch/`, no dependency on `Downloader`/`SourceSet`/`Policy`/`Stats`/`ResumeState`).
- **Custom `Source.Resolver`**: Provide dynamic URL resolution for mirrors with differing paths, pre-signed URLs, or expiring CDN tokens via `urlFor(key)`.
- **Custom `Policy`**: Read `Stats` (`emaBytesPerSec`, `consecutiveFailures`, `inFlight`, `lastSuccessAtMillis`, `isDisabled`) and return `Source` from `pick(...)` plus `Decision` (`RETRY_SAME`, `SWITCH_SOURCE`, `DISABLE_SOURCE`, `ABORT`) from `onFailure(...)`.

## Retry Decision Boundaries

`RETRY_SAME` pins the previous source; if another chunk has disabled it, selection falls back to the remaining available sources. `SWITCH_SOURCE` removes the failed source from that attempt's candidates before calling `Policy.pick`. If no alternative is available, the current backoff completes and source selection stops the chunk on the next loop without sending another request; resumable `.part`/`.meta` state is retained. With the default policy, a single remaining source can therefore stop after its second failure; six attempts and the time budget are ceilings, not guaranteed attempt counts. `DISABLE_SOURCE` still disables the source for the download. Existing `onSourceSwitch` notifications are preserved: `from` may equal `to` for an in-place retry. Availability uses each loop's `available()` snapshot; a later disable by another chunk does not retract an already selected or in-flight request.

## `Aria2Downloader` Behavioral Differences

`Aria2Downloader` shares `Request`, `SourceSet`, `Listener`, `Cancellation`, and `Result`, allowing drop-in backend switching at the call site, but enforces three different internals:

1. **Internal routing by `libaria2`**: All available URLs are resolved via `urlFor(key)` and passed together to `addUri`. Core `Policy`, `Stats`, and `Source.weight` do not participate; only `Request.chunks > 0` maps to aria2 `split`.
2. **Process-wide serialization**: Calls synchronize on `BUSY` and drive `libaria2` via single-threaded `runOnce` polling (with 200ms callback throttling and a 10s shutdown drain budget).
3. **Post-download verification**: Integrity checks run after `.a2part` completes. Verification failures delete both `.a2part` and `.a2part.aria2`, whereas network errors keep them for resumption.

## Extension FAQ

- **Why is `Cancellation` polled instead of using `Thread.interrupt()`?** Interrupts linger on caller worker threads and break unrelated downstream I/O after cancellation.
- **Why isn't `Source.maxChunks` enforced yet?** The field exists for API completeness and future per-source caps; today concurrency is bounded globally by `Builder.maxConcurrent` and balanced via `1.0 + inFlight` in `Policy.fastestFirst()`.
