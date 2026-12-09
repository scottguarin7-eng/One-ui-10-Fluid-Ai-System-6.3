# v0.6.2 source audit

## Findings corrected in this polish pass

1. **Ambient frame exception could continue looping:** an exception in the shared ambient animator previously entered generic transition recovery but did not explicitly stop the ambient animator. The failure path now stops that clock.
2. **Custom drawing/lifecycle exceptions had unguarded paths:** GlassCardView lifecycle callbacks, cached drawable bounds/draw, mascot size/draw and fallback icon size/draw now have defensive boundaries.
3. **Animation diagnostics mislabeled states:** compact/expanded pill and greeting entrance callback labels now match their actual transitions.
4. **Reminder action could accept inferred local time:** `setSameDayAlarm` now rejects relative/ambiguous or confirmation-required extractions even if date/time strings happen to parse.
5. **App context did not tint the glass material:** per-package accent palette now recolors cached shaders only when package changes; there are no new gradient allocations per animation frame.
6. **Panel expansion OR logic could retain stale height:** once a fraction callback has been observed, the fraction becomes the authoritative collapsed/expanded signal; height is fallback before that observation.
7. **Stale view tag/version could cause reuse confusion:** card tag and version identifiers are bumped to v0.6.2.
8. **Entry-point logging could theoretically throw from catch:** MainHook logging itself is guarded.

## Existing protections retained

- Classic Xposed entry point is scoped to `com.android.systemui` main process.
- Verified firmware classes/method descriptors are used; hook registration failures are isolated per hook.
- Every Xposed callback uses guarded exception handling and does not replace original notification arguments/results.
- Root host is weakly referenced; attachment checks include type, attached state and window token.
- View injections are tagged/reused; root detach removes the card and clears host state.
- Notification removal clears only the matching active token.
- Local and cloud workers are bounded and independent; AI results are request-token guarded.
- Missing/disabled/invalid/offline/rate-limited/timeout BYOK paths preserve on-device extraction.
- Notification text is not sent to cloud unless cloud analysis is enabled and credentials are usable.
- API key is stored through the module's encrypted Keystore-backed provider; no key is logged.
- SystemUI notifications are not modified, cancelled, or replaced.
- Calendar/Alarm/Map/Copy/Save/Quick Reply actions require user interaction; no background message send or automatic calendar insert occurs.
- Animators/listeners/observers/velocity trackers are cleaned up on cancellation/detach.

## Remaining validation boundary

Static source review is not a proof of zero defects. This source has not been built or run in an Android runtime in this environment. A clean CI compile and staged device testing are required before enabling it permanently. Firmware updates can change private Samsung hook signatures.
