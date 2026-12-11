## Context

See proposal.md. On 2026-11-05 the desktop logged successful client-owned call creation, connected WebRTC, and `transport=existingCall`. At the same times the adapter returned `voice_call_not_bound` before opening any upstream connection. Both voice overrides still point to the adapter, and the deployed source matches this checkout.

## Goals / Non-Goals

Support both native call-creation paths with the same local-key and pinned-account checks. Keep the change isolated to the optional helper. Do not change the pooled proxy's ownership rules, select another account, read desktop logs at runtime, or introduce another setting.

## Decisions

Use the existing attachment route and relay. For a previously unseen identifier, reserve an active binding synchronously before the first network await. A successful upstream handshake and protocol check establish acceptance under the pinned credential; a successful downstream upgrade commits the reservation. Any failed or cancelled setup removes it. Known binding conflicts retain their current denial path.

Check an existing expired binding before pruning unrelated expired records. Expiry remains bounded cache retention, not a permanent revocation record: after removal, a call must authenticate upstream again. Keep active reservations visible to pruning and count them against the same limit as pending creations.

Track the actual attachment handler while it awaits the upstream handshake. Shutdown cancels and awaits those handlers before closing established sockets, so a pending connection cannot outlive the service. Await the connection directly so a completed socket cannot be orphaned between a child future finishing and its caller receiving the result.

## Risks / Trade-offs

The local provider key now authorizes attempting attachment to client-created calls under the pinned account, not just calls observed at creation. Upstream authorization is the authority for previously unseen calls; local tests can establish identity forwarding and denial propagation but cannot independently prove OpenAI's private cross-account authorization behavior. Preserve the fixed upstream, no-redirect policy, and account pin, and do not generalize this path to the account pool.

The app's live flow still requires a fresh user voice attempt for end-to-end verification. Readiness and simulated transports cannot establish microphone or live-provider behavior.

## Migration Plan

After focused validation, back up the installed helper, replace only its source copy, and restart only the separate voice adapter when it has no active calls. Verify readiness and retry a fresh voice call. Roll back by restoring that copy and restarting the separate adapter. Model-provider configuration and codex-lb remain unchanged.
