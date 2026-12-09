# Bootloop prevention and safe LSPosed testing

## Before enabling

- Keep a copy of the known-good source ZIP and the previous working module APK.
- Do not replace `/system_ext/priv-app/SystemUI/SystemUI.apk`; install this as a normal LSPosed module APK.
- Confirm the device can enter Android safe mode or recovery and that LSPosed modules can be disabled from the recovery workflow supported by the installed LSPosed build.
- Keep the module disabled until the first clean debug build has installed successfully.
- Enable the module for **only** `com.android.systemui`; do not scope it to all apps.

## Staged enablement

1. Install the debug APK but leave the LSPosed module disabled.
2. Reboot once and confirm the phone reaches the launcher normally.
3. Enable FluidAiSystemUI only for `com.android.systemui` and reboot.
4. Wait for SystemUI to settle. Check `logcat`/LSPosed logs for `[FluidAI]` install and hook messages.
5. Open and collapse the notification shade several times. Verify exactly one card and no missed touch events.
6. Send one test notification, then dismiss it. Verify the AI card returns to greeting.
7. Rapidly send several messages, then remove the newest notification. Verify only the current token can update the card.
8. Test Quick Settings expansion, shade collapse, screen off/on, lockscreen visibility and rotation (if supported by the ROM).
9. Test offline / no API key / disabled cloud first. Local extraction should still appear; the stock notification must remain intact.
10. Only after the above passes, configure BYOK and test provider success, invalid key, rate limit and timeout.
11. Inspect SystemUI frame time and memory with Android Studio/Perfetto. Treat 60/120 FPS as a measured target, not a source-level guarantee.

## Immediate rollback

If SystemUI starts restarting, the notification shade disappears, or the device fails to reach the launcher:

1. Do not keep rebooting with the module enabled.
2. Use the LSPosed recovery/safe-mode method for the installed version to disable FluidAiSystemUI. The exact key combination/entry differs between LSPosed variants and device boot images; use the recovery instruction for the installed LSPosed build.
3. Reboot with the module disabled.
4. Capture the `[FluidAI]` log lines and SystemUI crash trace before re-enabling.
5. Keep the module disabled until the failing hook or callback is corrected and a new APK has been tested.

## Why this is safer than replacing SystemUI

The project is installed as a regular application/module and uses after-hooks around observed Samsung methods. It does not patch or overwrite Samsung's SystemUI APK, does not change the method result/arguments, and wraps hook callbacks and view operations in guarded error boundaries. This reduces risk but cannot make a third-party hook mathematically bootloop-proof: OEM lifecycle changes, verifier issues, memory pressure and framework bugs still require rollback testing.
