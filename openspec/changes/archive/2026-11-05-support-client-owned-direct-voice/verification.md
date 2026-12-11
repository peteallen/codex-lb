# Verification

## Evidence and scope

The installed desktop bundle creates `/wham/realtime/calls` through its ChatGPT session and requests an `existingCall` sideband from the app server. Correlated 2026-11-05 desktop and adapter logs show successful SDP/WebRTC setup followed by the adapter's local `voice_call_not_bound` 404. The adapter's installed source initially matched the checkout. No credentials, call ids, SDP, or transcripts are retained in this report.

## Implementation and scenario coverage

`VoiceAdapter.attach` authenticates before reserving a previously unseen call, uses only the fixed pinned-account upstream, and retains its reservation only after upstream protocol validation and downstream upgrade. Reservations count against shared capacity and remain active through upstream cleanup. Existing account/key/active conflicts fail without adoption; an expired inactive binding is discarded after rejecting the current request.

Route-level integration coverage exercises both call-creation flows, identity forwarding, frame relay, upstream rejection and redirects, invalid protocols, cancellation, timeout, downstream setup failure, duplicate attempts, shared capacity, known binding conflicts, and server shutdown while a handshake is pending. Shutdown owns and cancels the waiting handlers without detaching their upstream result ownership. The configuration helper tests cover selective changes and restoration.

## Validation limits

The final focused voice adapter/configuration suite passed all 70 tests. Ruff lint and format checks, targeted `ty` checks, and `git diff --check` passed. Strict validation passed for the change and all 51 existing specifications. Review covered reservation ownership, expiry, and cancellation; the pending-handshake shutdown regression drove an explicit handler cleanup fix.

The installed helper was backed up to `codex_voice_direct.before-client-owned-20261105.py` in its private application-support directory. An initial readiness timeout triggered a successful rollback; the LaunchAgent has a 30-second throttle. The update was then installed again and its separate LaunchAgent restarted successfully. Readiness returned `ready` with zero active calls. An authenticated local request for an unbound call without upgrade headers returned `400 voice_upgrade_required`, confirming the new handler is loaded without creating a call or sending audio. The installed source matches the checkout. Full live voice verification remains pending a user retry.

Simulated upstream tests establish adapter behavior, not OpenAI's private cross-account authorization or actual microphone/audio behavior. A fresh user voice attempt is required to verify the installed app's complete live flow. No pooled routing, database, provider configuration, Git commit, or PR is part of this change.
