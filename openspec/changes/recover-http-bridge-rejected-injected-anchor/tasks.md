## 1. Behavior

- [x] 1.1 Quarantine the session key and clear the durable anchor when upstream rejects a proxy-injected full-resend anchor with `previous_response_not_found`.
- [x] 1.2 Replay the client's unanchored payload once, on the same account, from the local previous-response recovery branch.
- [x] 1.3 Leave client-supplied anchors and delta-only payloads on their existing path.

## 2. Coverage

- [x] 2.1 Integration: rejected injected anchor on a full resend is recovered with an unanchored replay and the client sees a completed response.
- [x] 2.2 Integration: a completed replay clears the quarantine and the next full resend is anchored to the new response id.
- [x] 2.3 Integration: a client-supplied anchor rejection keeps its anchored rebind and records no quarantine.
- [x] 2.4 Integration: with the key quarantined for a rejected anchor, the next full resend takes a fresh connection unanchored.
- [x] 2.5 Unit: injected-anchor predicate, error classifiers, and the clear-and-quarantine helper.

## 3. Validation

- [x] 3.1 Run focused tests, ruff, and strict OpenSpec validation.
