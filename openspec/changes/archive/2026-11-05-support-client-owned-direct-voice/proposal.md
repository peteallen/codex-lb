## Why

The current desktop client creates voice calls itself, then asks its app server to attach to the existing call. The optional local voice adapter rejects these attachments with `404 voice_call_not_bound` because it only records calls created through its own HTTP route.

## What Changes

- Accept first attachments to client-created calls using the existing local bearer and pinned ChatGPT identity, subject to the fixed upstream accepting the WebSocket.
- Reserve bounded attachment capacity before connecting, reject concurrent attachments and known binding conflicts, and remove failed reservations.
- Preserve the older create-through-adapter flow and document the authentication and validation limits.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `local-voice-direct`: Support client-created call attachment without requiring prior local call creation.

## Impact

Only the optional standalone voice helper, its integration tests, and its owning spec and user documentation change. No base proxy routing, database schema, dependencies, provider configuration, or pooled-account selection changes.
