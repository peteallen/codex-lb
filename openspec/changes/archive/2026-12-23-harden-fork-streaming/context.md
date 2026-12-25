# Streaming reliability backports

## Scope

This change brings selected upstream behavior from Soju06/codex-lb to the fork at `9de76b102`. It keeps local account selection, voice routing, usage pricing and hourly reporting. It includes a fork-specific HTTP fallback correction.

| Upstream change | Adaptation |
| --- | --- |
| #2129 `c08517711` | AnyIO minimum 4.14 and lock cancellation regression |
| #1969 `6abb2abb9`, #2681 `5c59226fb` | Shared future wait and cancellation cleanup, with the helper from `310bfb2cb` and exception handling from `f94dd509c`. SSE source timeout propagation |
| #2011 `0002016ad` | Disable access records on the dedicated OAuth callback listener |
| #2731 `96c2d1465`, #2248 `6b3d031e5`, #2636 `c8ed450df` | Verify full prefix coverage, clear the matching rejected anchor in this fork's scoped state and signal idle upstream loss to native clients |
| #2816 `ec210c91b` | Preserve developer messages in Responses input, including prewarm and tool chains |
| #2792 `3a0535c0b` | Reserve unslimmed serialized bytes for non-bridge WebSocket streams, then release before socket cleanup |
| #1903 `f0ce37190` | Adapt the memory bound to the fork's asyncio bridge, with explicit failure for a stalled consumer. No disk spool or additional worker |
| #1696 `8a7d95605`, #1769 `5f2f72661`, #1766 `ef9c68e0f`, #2667 `d826219f6` | Separate controlled cancellations and failures in request lists, usage, dashboard, fleet and reports. Preserve the fork's hourly grouping and cache-write migration parent |

## Example and failure handling

A large screenshot turn can complete through HTTP and leave the client holding a response ID. Sending a small new message with that ID to upstream HTTP used to produce an unsupported-parameter error. Dropping the ID from that delta alone would lose context. The proxy now asks a native client to resend history using its normal continuity signal. The public WebSocket contract uses `stream_incomplete`. When a client already supplies a self-contained transcript matching the known complete prefix, the proxy sends the untrimmed input without the anchor to the resolved owner. A file conflict stops dispatch. The proxy retains fingerprints for proof, with no new transcript store.

For slow bridge consumers, the queue preserves accepted blocks in order until the consumer reads them or detaches. Two control entries signal failure and EOF when capacity runs out. The upstream reader remains responsible for settling the upstream outcome. Byte estimates cover retained Python strings in bridge queues, with a separate outbound serialized-byte allowance on non-bridge streams. These limits do not cap the RSS of the entire service.

## Rollout

The additive SQLite migration introduces `cancelled_count` and `upgrade_repair_from`. Older archived buckets retain their original classification where no supported repair applies. Recent raw-data-backed buckets can be recomputed. Filters recognize legacy interrupted rows without rewriting raw history. Existing usage totals still include cancellations.

During coordinated maintenance, preserve the working release and its database, use a consistent copy for the new release, and validate startup, readiness, account access and a follow-up turn before resuming clients. Keep a recovery path independent of proxy access. Returning to an earlier snapshot discards newer activity from the active store and does not undo external credential rotation.
