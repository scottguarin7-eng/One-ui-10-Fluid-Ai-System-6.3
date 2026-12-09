# Static source audit — FluidAiSystemUI v0.6.2

**Result: 82 / 82 deterministic source checks passed.**

The reproducible checker is `tools/source_audit.py`; CI executes it before the Android Gradle build. These are source invariant checks, not a substitute for a successful Android Gradle compile or handset runtime testing.

```text
FluidAiSystemUI v0.6.2 source audit: 82/82 passed
PASS 01. project version is v0.6.2
PASS 02. project targets Android API 35
PASS 03. minimum Android API is 26
PASS 04. Xposed API 82 remains compileOnly
PASS 05. entry point targets SystemUI only
PASS 06. entry point guards non-main process
PASS 07. entry point catches Throwable
PASS 08. entry point logging is guarded
PASS 09. verified shade root class present
PASS 10. root attach hook present
PASS 11. root detach hook present
PASS 12. root window-visibility hook present
PASS 13. verified panel controller present
PASS 14. expanded fraction hook present
PASS 15. expanded height hook present
PASS 16. verified notification callback class present
PASS 17. post callback hook present
PASS 18. remove callback hook present
PASS 19. hooks use after callback
PASS 20. hook code does not replace callbacks before originals
PASS 21. RankingMap accepts posted key
PASS 22. host reference is weak
PASS 23. host attachment is verified
PASS 24. host window token is verified
PASS 25. single versioned card tag is used
PASS 26. pending notification survives missing root
PASS 27. latest request generation token exists
PASS 28. duplicate key and post-time pair is checked
PASS 29. matching removal clears the corresponding notification
PASS 30. hook callbacks are guarded
PASS 31. local worker pool is bounded
PASS 32. cloud work uses a separate bounded pool
PASS 33. action work uses a bounded pool
PASS 34. local analyzer runs before cloud enrichment
PASS 35. cloud failure retains local result
PASS 36. stale results use current-token checks
PASS 37. payload size is capped
PASS 38. MessagingStyle history is bounded
PASS 39. legacy MessagingStyle parser is retained
PASS 40. API 30 MessagingStyle parser has version guard
PASS 41. BYOK provider selection remains
PASS 42. BYOK key field remains
PASS 43. cloud enable/disable control remains
PASS 44. blank key preserves existing key
PASS 45. explicit key clearing remains
PASS 46. AES-GCM encryption remains
PASS 47. Android Keystore remains
PASS 48. cloud defaults disabled
PASS 49. provider validates Binder caller
PASS 50. provider returns extraction not API key
PASS 51. AI endpoint requires HTTPS
PASS 52. AI connect timeout is configured
PASS 53. AI read timeout is configured
PASS 54. AI response size cap exists
PASS 55. AI context includes timezone
PASS 56. local OTP pattern exists
PASS 57. local URL and tracking patterns exist
PASS 58. local time/date ambiguity is represented
PASS 59. local urgency triage exists
PASS 60. calendar opens insert form
PASS 61. OTP copy validates code length
PASS 62. map action exists
PASS 63. URL action allows only HTTP(S)
PASS 64. alarm requires exact unambiguous time
PASS 65. calendar/action handoff is user initiated
PASS 66. notification state hides schedule and mascot
PASS 67. replacement transition does not restore greeting
PASS 68. compact state uses compact height
PASS 69. hardware layer is temporary
PASS 70. active transition animators are cancelled
PASS 71. ambient motion has one visible-only driver
PASS 72. animation observer is unregistered
PASS 73. detach recycles velocity tracker
PASS 74. gesture velocity controls collapse/expand
PASS 75. app glass tint is cached
PASS 76. manifest blocks cleartext traffic
PASS 77. manifest disables backup
PASS 78. CI installs JDK 17
PASS 79. CI installs Gradle 8.9
PASS 80. CI builds the debug APK
PASS 81. CI verifies and uploads the APK
PASS 82. production Kotlin has no TODO/FIXME placeholders
```

## Verification boundary

- The standalone Kotlin parser scan produced no parser-shaped diagnostics. It cannot resolve Android or Xposed symbols because this environment does not contain `android.jar`, Android SDK Platform 35, or the Xposed API JAR.
- No Android Gradle build was run here: Gradle and the Android SDK are not installed in this environment. The GitHub Actions workflow builds the actual debug APK after the repository is pushed.
- No LSPosed runtime install, reboot, Samsung layout/touch geometry validation, Perfetto capture, thermal/battery profiling, or 60/120 FPS measurement was performed.
- The card is a tagged overlay in `NotificationShadeWindowView`; it does not modify `NotificationStackScrollLayout` or implement a native status-bar icon-to-card morph.
- The glass uses cached translucent shaders/highlight, not a wallpaper/sibling backdrop blur. `RenderEffect` on this child alone would blur only the child content.

Do not interpret this audit as proof of zero defects or a bootloop-proof guarantee. Use the staged test and immediate rollback guide before enabling the module permanently.
