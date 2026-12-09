#!/usr/bin/env python3
"""Deterministic source-level regression checks for FluidAiSystemUI v0.6.3.

This does not replace Android/Gradle compilation or target-device testing. It checks
critical source invariants before CI spends time on the Android toolchain.
"""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def read(relative: str) -> str:
    path = ROOT / relative
    if not path.is_file():
        raise FileNotFoundError(relative)
    return path.read_text(encoding="utf-8")


files = {
    "main": read("app/src/main/java/dev/sandul/fluidai/hook/MainHook.kt"),
    "injector": read("app/src/main/java/dev/sandul/fluidai/hook/SystemUiInjector.kt"),
    "glass": read("app/src/main/java/dev/sandul/fluidai/ui/GlassCardView.kt"),
    "preview": read("app/src/main/java/dev/sandul/fluidai/PreviewActivity.kt"),
    "settings": read("app/src/main/java/dev/sandul/fluidai/ui/SettingsActivity.kt"),
    "analyzer": read("app/src/main/java/dev/sandul/fluidai/ai/LocalNotificationAnalyzer.kt"),
    "ai": read("app/src/main/java/dev/sandul/fluidai/ai/AiExtractionClient.kt"),
    "config": read("app/src/main/java/dev/sandul/fluidai/security/EncryptedConfigStore.kt"),
    "provider": read("app/src/main/java/dev/sandul/fluidai/provider/FluidAiConfigProvider.kt"),
    "actions": read("app/src/main/java/dev/sandul/fluidai/actions/ActionDispatcher.kt"),
    "models": read("app/src/main/java/dev/sandul/fluidai/data/FluidAiModels.kt"),
    "gradle": read("app/build.gradle.kts"),
    "manifest": read("app/src/main/AndroidManifest.xml"),
    "workflow": read(".github/workflows/build-apk.yml"),
}

checks: list[tuple[str, bool]] = []


def check(name: str, condition: bool) -> None:
    checks.append((name, bool(condition)))


def has(file: str, *needles: str) -> bool:
    return all(needle in files[file] for needle in needles)


# Build identity and Xposed scope.
check("project version is v0.6.3", 'versionName = "0.6.3-fluid-transition"' in files["gradle"] and "versionCode = 9" in files["gradle"])
check("project targets Android API 35", "compileSdk = 35" in files["gradle"])
check("minimum Android API is 26", "minSdk = 26" in files["gradle"])
check("Xposed API 82 remains compileOnly", "de.robv.android.xposed:api:82" in read("app/build.gradle.kts"))
check("entry point targets SystemUI only", 'TARGET_PACKAGE = "com.android.systemui"' in files["main"])
check("entry point guards non-main process", "processName != TARGET_PACKAGE" in files["main"])
check("entry point catches Throwable", "catch (t: Throwable)" in files["main"])
check("entry point logging is guarded", "private fun safeLog" in files["main"])

# Firmware hooks and stock-pipeline preservation.
check("verified shade root class present", 'ROOT_CLASS = "com.android.systemui.shade.NotificationShadeWindowView"' in files["injector"])
check("root attach hook present", '"onAttachedToWindow"' in files["injector"])
check("root detach hook present", '"onDetachedFromWindow"' in files["injector"])
check("root window-visibility hook present", '"onWindowVisibilityChanged"' in files["injector"])
check("verified panel controller present", 'PANEL_CONTROLLER_CLASS =\n        "com.android.systemui.shade.NotificationPanelViewController"' in files["injector"])
check("expanded fraction hook present", '"setExpandedFraction"' in files["injector"])
check("expanded height hook present", '"setExpandedHeightInternal"' in files["injector"])
check("verified notification callback class present", 'NotifCollection\\$1' in files["injector"])
check("post callback hook present", '"onNotificationPosted"' in files["injector"])
check("remove callback hook present", '"onNotificationRemoved"' in files["injector"])
check("hooks use after callback", "afterHookedMethod" in files["injector"])
check("hook code does not replace callbacks before originals", "beforeHookedMethod" not in files["injector"])
check("RankingMap accepts posted key", "ranking.getRanking(key" in files["injector"])
check("host reference is weak", "WeakReference<FrameLayout>" in files["injector"])
check("host attachment is verified", "host.isAttachedToWindow" in files["injector"])
check("host window token is verified", "host.windowToken == null" in files["injector"])
check("single versioned card tag is used", "FLUID_CARD_V063" in files["injector"])
check("pending notification survives missing root", "pendingRawNotification" in files["injector"])
check("latest request generation token exists", "data class RequestToken" in files["injector"] and "generation.incrementAndGet()" in files["injector"])
check("duplicate key and post-time pair is checked", "previousToken.postTime == postTime" in files["injector"])
check("matching removal clears the corresponding notification", "clearMatchingToken(key, postTime" in files["injector"])
check("hook callbacks are guarded", "guardedHookCallback" in files["injector"] and "private fun safely(" in files["injector"])

# Bounded work, instant-first and fallback behavior.
check("local worker pool is bounded", "ArrayBlockingQueue<Runnable>(6)" in files["injector"])
check("cloud work uses a separate bounded pool", "ArrayBlockingQueue<Runnable>(1)" in files["injector"])
check("action work uses a bounded pool", "ArrayBlockingQueue<Runnable>(8)" in files["injector"])
check("local analyzer runs before cloud enrichment", files["injector"].find("LocalNotificationAnalyzer.analyze") < files["injector"].find("enqueueCloudEnrichment(context"))
check("cloud failure retains local result", "retained local extraction" in files["injector"])
check("stale results use current-token checks", "isCurrent(token)" in files["injector"])
check("payload size is capped", "MAX_MESSAGE_LENGTH = 4_000" in files["injector"])
check("MessagingStyle history is bounded", "MAX_MESSAGING_LINES = 25" in files["injector"])
check("legacy MessagingStyle parser is retained", 'getCharSequence("text")' in files["injector"])
check("API 30 MessagingStyle parser has version guard", "Build.VERSION.SDK_INT >= Build.VERSION_CODES.R" in files["injector"])

# BYOK and provider security.
check("BYOK provider selection remains", all(token in files["settings"] for token in ["OpenAI", "OpenRouter", "Custom OpenAI-compatible"]))
check("BYOK key field remains", "apiKeyInput" in files["settings"])
check("cloud enable/disable control remains", "cloudSwitch" in files["settings"])
check("blank key preserves existing key", "replacementApiKey = key" in files["settings"])
check("explicit key clearing remains", "store.clearSecret()" in files["settings"])
check("AES-GCM encryption remains", 'TRANSFORMATION = "AES/GCM/NoPadding"' in files["config"])
check("Android Keystore remains", 'ANDROID_KEY_STORE = "AndroidKeyStore"' in files["config"])
check("cloud defaults disabled", "getBoolean(KEY_CLOUD_ENABLED, false)" in files["config"])
check("provider validates Binder caller", "Binder.getCallingUid()" in files["provider"] and 'SYSTEM_UI_PACKAGE = "com.android.systemui"' in files["provider"])
check("provider returns extraction not API key", 'putString("extraction_json"' in files["provider"] and 'putString("api_key"' not in files["provider"])
check("AI endpoint requires HTTPS", 'url.protocol.equals("https"' in files["ai"])
check("AI connect timeout is configured", "connectTimeout = CONNECT_TIMEOUT_MS" in files["ai"])
check("AI read timeout is configured", "readTimeout = READ_TIMEOUT_MS" in files["ai"])
check("AI response size cap exists", "MAX_RESPONSE_BYTES" in files["ai"])
check("AI context includes timezone", 'put("timezone", zone.id)' in files["ai"])

# Local extraction and safe user-confirmed actions.
check("local OTP pattern exists", "otpPattern" in files["analyzer"])
check("local URL and tracking patterns exist", "urlPattern" in files["analyzer"] and "trackingPattern" in files["analyzer"])
check("local time/date ambiguity is represented", "isRelativeOrAmbiguous" in files["analyzer"] and "needsUserConfirmation" in files["analyzer"])
check("local urgency triage exists", "urgencyWords" in files["analyzer"] and "promoWords" in files["analyzer"])
check("calendar opens insert form", "Intent.ACTION_INSERT" in files["actions"])
check("OTP copy validates code length", "safeCode.length !in 4..8" in files["actions"])
check("map action exists", '"geo:0,0?q=' in files["actions"])
check("URL action allows only HTTP(S)", 'scheme !in setOf("https", "http")' in files["actions"])
check("alarm requires exact unambiguous time", "!extraction.hasExactDateTime() || extraction.needsUserConfirmation || extraction.isRelativeOrAmbiguous" in files["actions"])
check("calendar/action handoff is user initiated", "All external actions are explicit user-initiated intents" in files["actions"])

# UI isolation, motion lifecycle and safe packaging.
check("notification state hides greeting while preserving the expanded-card mascot", "greeting.visibility = View.GONE" in files["glass"] and "contextBlock.visibility = View.GONE" in files["glass"] and "mascot.visibility = if (compactNotification) View.GONE else View.VISIBLE" in files["glass"])
check("replacement transition stages outgoing and incoming text", "A notification replacement is a two-phase handoff" in files["glass"] and "contentSwapped" in files["glass"])
check("mascot badge restores with alpha/scale instead of popping", "restoreMascot: Boolean" in files["glass"] and "mascot.alpha = lerp(mascotStartAlpha, 1f, f)" in files["glass"])
check("compact state uses compact height", "CARD_NOTIFICATION_COMPACT_HEIGHT_DP" in files["glass"])
check("replacement and compact/expand geometry interpolate height", files["glass"].count("setCardHeightPx((startCardHeightPx + (targetCardHeightPx - startCardHeightPx) * f).toInt())") >= 4)
check("hardware layer is temporary", "setLayerType(View.LAYER_TYPE_HARDWARE" in files["glass"] and "setLayerType(originalType, null)" in files["glass"])
check("active transition animators are cancelled", "private fun cancelActiveAnimator()" in files["glass"])
check("ambient motion has one visible-only driver", "private fun startAmbientMotion()" in files["glass"] and "isEffectivelyVisible()" in files["glass"])
check("animation observer is unregistered", "unregisterAnimationScaleObserver()" in files["glass"])
check("detach recycles velocity tracker", "pillVelocityTracker?.recycle()" in files["glass"])
check("gesture velocity controls collapse/expand", "velocityY < -520f" in files["glass"] and "velocityY > 520f" in files["glass"])
check("request generation reaches the card", "showProcessing(cardData, token.generation, animateReplacement = true)" in files["injector"] and "showProcessing(cached, token.generation, animateReplacement = false)" in files["injector"])
check("preview uses the request-generation card API", "requestGeneration = now" in files["preview"])
check("notification wave reuses paths and paints", "notificationWavePath = Path()" in files["glass"] and "waveHaloPaint = Paint" in files["glass"] and "setNotificationWaveProgress" in files["glass"])
check("wave is clipped to the rounded glass card", "canvas.clipPath(roundedClipPath)" in files["glass"])
check("deferred AI result avoids replacing content mid-transition", "pendingContentUpdate" in files["glass"] and "finishNotificationTransition" in files["glass"])
check("compact/expand completion drains deferred AI updates", "finishLayoutTransition" in files["glass"] and "pending?.invoke()" in files["glass"])
check("temporary hardware layer restores its prior type", "transitionOriginalLayerType" in files["glass"] and "setLayerType(originalType, null)" in files["glass"])
check("dismissal and detach reset notification wave and queued UI update", "setNotificationWaveProgress(null)" in files["glass"] and "discard deferred UI update" in files["glass"])
check("app glass tint is cached", "setAccentColor" in files["glass"] and "rebuildShaders()" in files["glass"])
check("manifest blocks cleartext traffic", 'android:usesCleartextTraffic="false"' in files["manifest"])
check("manifest disables backup", 'android:allowBackup="false"' in files["manifest"])
check("CI installs JDK 17", "java-version: '17'" in files["workflow"])
check("CI installs Gradle 8.9", "gradle-version: '8.9'" in files["workflow"])
check("CI builds the debug APK", ":app:assembleDebug" in files["workflow"])
check("CI verifies and uploads the APK", "test -s \"$APK_PATH\"" in files["workflow"] and "actions/upload-artifact@v4" in files["workflow"])

# Scan production Kotlin for unfinished markers. Documentation may describe TODOs as a concept.
production = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "app/src/main/java").rglob("*.kt"))
check("production Kotlin has no TODO/FIXME placeholders", "TODO" not in production and "FIXME" not in production)

failed = [name for name, passed in checks if not passed]
print(f"FluidAiSystemUI v0.6.3 source audit: {len(checks) - len(failed)}/{len(checks)} passed")
for index, (name, passed) in enumerate(checks, start=1):
    print(f"{'PASS' if passed else 'FAIL'} {index:02d}. {name}")
if failed:
    print("\nFailed checks:", file=sys.stderr)
    for name in failed:
        print(f" - {name}", file=sys.stderr)
    sys.exit(1)
