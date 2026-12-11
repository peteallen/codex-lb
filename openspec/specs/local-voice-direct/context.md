# Local Voice Direct Context

## Purpose and decision

This optional helper separates voice call setup and control from the account pool while ordinary model requests keep using codex-lb. It supports the installed official client's private route shape; WebRTC audio already travels directly to OpenAI. It is a diagnostic isolation option, not evidence that the load balancer caused choppy audio or disconnected calls.

Codex CLI `0.158.0-alpha.2.1` includes `experimental_realtime_ws_base_url` and `experimental_realtime_webrtc_call_base_url`. The upstream source reviewed at `openai/codex` commit `e07e58c8429019de78b138d7138deaaf7f3ef22c` applies those URL overrides after deriving authentication from the selected provider (`core/src/client.rs`, `core/src/realtime_conversation.rs`, and `model-provider/src/auth.rs`). Pointing the URLs straight at OpenAI would therefore send the provider's proxy key. The adapter replaces that credential with the explicitly selected existing ChatGPT identity.

## Boundaries and example

With model calls on `http://127.0.0.1:2455/backend-api/codex`, run a separate adapter on `127.0.0.1:2456` and set both voice URL overrides to `http://127.0.0.1:2456/backend-api/codex`. The adapter validates the existing local provider bearer, creates a call at `chatgpt.com`, and attaches its control WebSocket at `api.openai.com/v1/live/{call_id}` with the same selected account. It never selects or decrypts a pooled account, imports the base application, or writes its database.

The desktop bundle observed on 2026-11-05, with Codex CLI `0.166.0-alpha.6`, creates calls through its authenticated ChatGPT webview at `/wham/realtime/calls?intent=quicksilver&architecture=avas`. It then requests `thread/realtime/start` with `transport.type=existingCall` and the returned call id. The webview creation request does not use the app-server's voice URL overrides. For example, a successful desktop WebRTC connection can therefore be followed by a local `voice_call_not_bound` 404 with an older adapter. This is a compatibility failure before the upstream sideband handshake, not evidence of an audio transport failure.

For this desktop flow, the adapter authenticates the configured local bearer and reserves a bounded first attachment, then sends the pinned OAuth credential to the same fixed upstream. Only successful upstream and downstream setup retain the binding. OpenAI's authenticated handshake decides access to an externally created call; a local memory record cannot prove its creation provenance. The local bearer grants voice attachment privileges under the pinned account, so keep it private. The desktop's ChatGPT session must have access to the same call as that pinned login. The helper never tries another identity on denial. Local integration tests prove credential forwarding and rejection handling, not independent enforcement of OpenAI's private cross-account authorization.

The installed source copy and LaunchAgent are independent of codex-lb, although they use the existing Python environment. Updating the checkout alone does not replace that copy. Removing that environment breaks the helper. Voice usage belongs to the account creating the call and does not enter the pooled dashboard's request history. No new Platform API key is needed.

## Credentials and failures

The selected email and account id are pinned at installation. Each call/attachment rereads the official login and local provider key. Fresh credentials for the same account are accepted; expired, mismatched, malformed, or missing credentials produce fixed errors. Local claim checks establish consistency with the selected login; OpenAI validates the token. The helper deliberately never rotates Codex's shared refresh token. If Codex has not renewed the login, sign into that same account again.

Bindings expire after an hour and are bounded to 32 outstanding calls, including in-flight creations and first attachments. They are process-local digests. Existing duplicate-active, cross-key, cross-account, and expired bindings fail closed. A previously unseen call can attach only after upstream authentication succeeds; failed or cancelled first attempts release their reservation. Cache expiry and restarts remove local records, so they are not permanent call revocation mechanisms. Upstream redirects and automatic call replay are disabled. Payload/frame size and shutdown cleanup are bounded; an established WebSocket has no whole-session or receive-idle timeout.

Logs contain only fixed categories, close direction/code, and duration. Tokens, account identity, call ids, queries, SDP, audio, transcripts, close reasons, and exception text stay out of logs. Readiness checks local credentials only; a successful OpenAI account probe establishes authentication/connectivity but does not prove voice quality.

## Operation and rollback

Follow [the user guide](../../../docs/live-voice.md#optional-local-voice-bypass). Verify the helper is ready before applying URLs with `scripts/codex_voice_config.py`. Its private backup retains the old voice values; selective restoration preserves unrelated later configuration edits. Restart the official client to load the changed settings and start a fresh call. Do not restart codex-lb for this change.
