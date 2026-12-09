# Changelog

## v0.6.3 — fluid notification transition

- Added a single in-card, rounded-clip water/light wave pass and a subtle app-accent edge glow during notification arrival and content replacement. The wave reuses cached paths and paints and is driven by the existing transition animator.
- Reworked notification replacement into a two-phase handoff: the current pill and text fade/shift out, the new content is bound after the outgoing phase, then sender/title/details/action rows enter with a short stagger.
- Added request-generation awareness so an actual new notification receives the full motion while the decoded payload for the same notification uses a quieter refinement morph.
- Deferred fast local AI results until the active content handoff completes, preventing a placeholder/refinement race from overwriting the final summary.
- Kept the cyan mascot badge at the lower-right of expanded cards; compact/collapse hides it with a short fade and expand restores it smoothly.
- Restored the original view layer type after transition cleanup, including greeting entrance/return paths, cancellation and callback failure. The wave resets on stable, hidden, dismissed and detached states.
- Preserved the bounded local-first extraction queue, separate optional BYOK cloud executor, current-token checks, encrypted provider/key storage and explicit user-action flow.
- Bumped the Android version to `0.6.3-fluid-transition` / versionCode 9 and updated the GitHub Actions artifact label.

## v0.6.2 — notification reliability polish

- Preserved BYOK provider selection, endpoint/model settings, encrypted Android Keystore key storage, and the cloud enable/disable preference.
- Kept notification presentation instant-first; local extraction runs on a bounded worker and BYOK enrichment is isolated on a separate bounded executor.
- Cloud disabled, missing key, invalid key, offline, timeout, rate-limit, and provider failures retain the local extraction instead of blocking or replacing it with an error-only state.
- Hardened the firmware-mapped SystemUI hooks, weak-host lifecycle, pending-notification replay, matching dismissal, token guards, and safe UI posts.
- Hardened view/animator callbacks, detach cleanup, hardware-layer reset, compact/expanded pill geometry, and app-tinted cached glass shaders.
- Preserved user-confirmed calendar/map/reminder/copy/save actions and fail-closed date/time handling.
- Added a reproducible 82-check source audit and GitHub Actions workflow for a JDK 17 / Android SDK 35 / Gradle 8.9 debug APK build.

## Known limits

- The module is an overlay inside Samsung's notification shade; it does not alter the native status-bar icon or notification stack implementation.
- The glass material is translucent/cached, not a true wallpaper backdrop blur.
- The source has not been Gradle-compiled or device-tested in the authoring environment. FPS, ANR behavior, hook compatibility and boot safety require target-device validation.
