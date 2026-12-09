# v0.6.3 patch notes — notification wave/glow transition

This patch updates the supplied v0.6.2 tree in place. The complete modified Kotlin source is included; `FluidAiSystemUI-v0.6.3.patch` is also provided alongside the ZIP for review or application against the original archive.

## Reference-video behavior implemented

- Greeting headline/context copy fades away while the cyan mascot remains anchored at the lower-right of the expanded card.
- The sender/app pill enters from slightly above with a restrained scale settle; the AI summary/details region fades and rises into place below it.
- A notification replacement is staged: outgoing content fades and drifts first, the new payload is bound at the midpoint, and the incoming status/title/details/action rows appear with a subtle stagger.
- A single low-amplitude water/light wave travels across the card during the handoff. A matching app-accent halo and white core line are clipped to the card's rounded shape.
- Same-notification placeholder-to-decoded refinement uses a reduced wave strength; a genuinely new notification receives the full pulse.
- Collapse fades/scales the mascot away; expand or a new message restores it with alpha/scale instead of an immediate pop. Card height interpolates within the same animator for collapse, expand, replacement from compact/expanded states, and return to greeting, avoiding a geometry snap. The notification card keeps its details/action content cleanly separated from the mascot area.

## Source changes

### `app/src/main/java/dev/sandul/fluidai/ui/GlassCardView.kt`

- `showProcessing` now accepts `requestGeneration: Long` and an `animateReplacement` flag.
- Added `bindProcessingContent`, `animatePillReplacement`, `animateContentRefresh`, `finishNotificationTransition`, and notification-row alpha/translation helpers. Card height is interpolated by the active transition animator during replace/collapse/expand/dismiss.
- AI result/failure updates are queued while another transition is active, then applied through a short cross-fade instead of replacing visible text mid-frame. Compact/expand completion also drains queued results, including when the card remains compact.
- `CachedGlassDrawable` now owns a preallocated rounded clip path, one reusable wave path, and two reusable stroke paints. The wave is only rasterized during a handoff, uses 18 line segments, and does not allocate a bitmap, blur, `RenderEffect`, or shader per frame.
- Hardware-layer setup records and restores the exact prior layer type. Cancellation, stable-state, error and detach paths reset the wave and clear deferred UI closures.

### `app/src/main/java/dev/sandul/fluidai/hook/SystemUiInjector.kt`

- The card tag is versioned to `FLUID_CARD_V063`.
- The request token's generation is passed through the UI call so animation strength can distinguish new posts from decode refinements.
- Cached-card restoration is non-animated. Live arrival/refinement continues to use the existing token validation and local-first worker pipeline.
- No BYOK/provider/key/extraction code path was moved into the view or changed by this transition patch.

### Other files

- `PreviewActivity.kt` now calls the generation-aware API.
- `app/build.gradle.kts` bumps versionCode to 9 and versionName to `0.6.3-fluid-transition`.
- `.github/workflows/build-apk.yml` uploads the artifact as `FluidAiSystemUI-v0.6.3-debug-apk` and continues to run the source audit before `:app:assembleDebug`.
- README, changelog, notification architecture and build-status notes were updated.
- `tools/source_audit.py` contains 89 deterministic source-level invariants.

## API change for callers

Before:

```kotlin
card.showProcessing(notificationCardData)
```

Now:

```kotlin
card.showProcessing(
    notificationCardData,
    requestGeneration = token.generation,
    animateReplacement = true
)
```

For restoring an already displayed cached card, use `animateReplacement = false`.

## Validation boundary

`python3 tools/source_audit.py` passes 92/92 checks. This is a source-level regression audit only. The authoring environment does not have Gradle or the Android SDK installed, so no APK compilation, emulator/device launch, LSPosed hook test, Perfetto frame profile or reboot/bootloop test is claimed. GitHub Actions is configured to perform the actual Android debug APK build after upload.
