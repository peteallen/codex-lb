## Why

HTTP fallback sends unsupported previous_response_id values. Guessing the missing prefix can silently lose context. Cancellation races can stall other users, and interrupted turns inflate the error rate.

## What Changes

- Require proof before dropping an anchor and request a complete resend when unavailable.
- Bound streaming memory, protect cleanup, propagate source timeouts and suppress callback access logging.
- Separate cancellations in metrics and lists.

## Capabilities

### New Capabilities

- usage-error-metrics
- oauth-callback-privacy

### Modified Capabilities

- responses-api-compat
- chat-completions-compat
- proxy-admission-control

## Impact

Proxy, OAuth listener, dashboard, AnyIO and additive hourly usage counters. Stage offline and coordinate activation separately.
