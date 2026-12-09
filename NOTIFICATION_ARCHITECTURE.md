# Notification architecture and reliability contracts

## Main-thread contract

The SystemUI callback performs only bounded validation/token bookkeeping and queues work. The card is posted to the shade root immediately with the raw title/message/time already available from the notification. Bundle decoding, MessagingStyle extraction, app label/icon lookup, regular expressions, local extraction, JSON parsing and cloud HTTP requests run off the SystemUI main thread.

Two independent bounded executors are used:

- Local decode/extraction: two workers and a six-entry queue.
- Optional BYOK enrichment: one worker and a one-entry queue.

The queues use latest-wins rejection behavior. Every result carries a request token (notification key, post time and generation). A result is ignored if the token is no longer active or the worker was interrupted. The local result is delivered before cloud enrichment starts. A failed/disabled/missing cloud request retains that local result.

## State priority

`GREETING → PROCESSING → READY/ERROR → GREETING`

The incoming notification owns the card. The greeting headline/context copy fades away, while the cyan mascot badge remains at the lower-right of expanded cards. The sender pill arrives above the summary/details region. Replacement is a two-phase handoff: the outgoing pill and text fade/shift first, the new content is bound only after the outgoing phase, and the incoming rows stagger into place. The injector passes the request generation so a genuinely new notification gets the full wave while a placeholder-to-decoded update for the same notification uses a quieter pass. A rapid new notification supersedes older content/cloud work. Dismissal of the active notification clears only the matching token.

## External actions

- Calendar: launches `ACTION_INSERT` with prefilled data; the user reviews and saves.
- Reminder: only a confirmed exact same-day future time can launch the AlarmClock UI.
- OTP: copies a validated 4–8 digit code after the user taps the chip.
- Map / URL / tracking: opens an explicit chooser/VIEW intent after tap; URL scheme and host are validated.
- Save details: encrypted local storage via the module content provider; source key deduplicates reposts.
- Quick reply: copies a hint; it does not send a message.

No action runs because an AI model recommended it. A user tap is required.

## Glass/motion contract

`GlassCardView` owns one `ValueAnimator` for a transition and one ambient animator. A new transition cancels the old animator. The drawable uses a rounded clip path, one preallocated ripple path and two preallocated stroke paints for a short water/light wave; there is no blur, bitmap, `RenderEffect`, or per-frame shader allocation. Edge glow and the wave are driven by the same one-shot animator as the text transition. Temporary hardware layers restore the prior layer type on finish/cancel/error. The wave resets when the card becomes stable, hidden, dismissed or detached. Ambient animation runs only while the view is attached, visible, shade-expanded and system animation scale is enabled. Cached paint/path/shader objects are reused; gradients rebuild only on app accent or bounds changes.

The tint is a deterministic app-package palette, not an average of the app icon; image-color extraction is intentionally excluded from the hot path. The card uses a translucent cached glass surface. A child `RenderEffect` is not backdrop blur.

## Firmware boundary

The class/method descriptors recorded in `APK_ANALYSIS_STATUS.md` were read from the supplied target `SystemUI.apk`. Xposed hooks are after-hooks; they must be revalidated after any Samsung OTA because private class names/descriptors can change.
