# FluidAiSystemUI — firmware APK verification and v0.6.1 hook map

## Source APK provenance

| Field | Value |
|---|---|
| Uploaded source | `SystemUI.apk` |
| Device path reported by owner | `/system_ext/priv-app/SystemUI/SystemUI.apk` |
| Device build identifier reported by owner | `CP2A.260605.016-A075FXXS7DZK3` |
| APK size | 96,720,640 bytes (92.23 MiB) |
| APK SHA-256 | `228efc07f421694957cf413581b765656b192287fd8c311d0e040cdbaad7b993` |
| DEX files | `classes.dex` through `classes5.dex` (five files) |
| Relevant classes/methods | `classes3.dex` |

The APK ZIP container, five DEX files, DEX string/type/prototype/method/class tables, and relevant method descriptors were inspected. The build identifier is the device provenance reported by the owner; it was not independently read from a connected device property.

## 1. Shade root and lifecycle methods

**Verified class:**

```text
com.android.systemui.shade.NotificationShadeWindowView
```

**Verified superclass chain:**

```text
NotificationShadeWindowView
  -> com.android.systemui.scene.ui.view.WindowRootView
  -> android.widget.FrameLayout
```

**Declared methods in `classes3.dex`:**

```text
Lcom/android/systemui/shade/NotificationShadeWindowView;->onAttachedToWindow()V
Lcom/android/systemui/shade/NotificationShadeWindowView;->onDetachedFromWindow()V
Lcom/android/systemui/shade/NotificationShadeWindowView;->onWindowVisibilityChanged(I)V
```

The `NotificationShadeWindowViewController` constructor accepts a `NotificationShadeWindowView`, corroborating its role as the shade root. The module adds one tagged `GlassCardView` to this `FrameLayout`, removes it on detach, holds the host weakly, and pauses motion on window/visibility changes.

Static APK inspection verifies the class and descriptors; it cannot establish all live lifecycle timings on every shade, Quick Settings, keyguard, rotation, or display configuration.

## 2. Notification callback and argument mapping

**Verified callback:**

```text
Lcom/android/systemui/statusbar/notification/collection/NotifCollection$1;->onNotificationPosted(
  Landroid/service/notification/StatusBarNotification;
  Landroid/service/notification/NotificationListenerService$RankingMap;
)V
```

Argument mapping in the after-hook:

| Argument | DEX-verified type | Use |
|---|---|---|
| `args[0]` | `StatusBarNotification` | Key, package, post time, notification payload |
| `args[1]` | `NotificationListenerService.RankingMap` | Acceptance check |

The bytecode checks the notification key using `RankingMap.getRanking(key, Ranking)`. On success, it proceeds into `NotifCollection.postNotification(...)`, ranking application, and collection event dispatch. Fluid AI repeats the ranking validity check in an after-hook and does not alter arguments, return value, exception state, cancellation state, or stock collection dispatch.

**Verified removal callback:**

```text
Lcom/android/systemui/statusbar/notification/collection/NotifCollection$1;->onNotificationRemoved(
  Landroid/service/notification/StatusBarNotification;
  Landroid/service/notification/NotificationListenerService$RankingMap;
  I
)V
```

The first argument supplies the notification key and post time. Both values must match the active request token before the card is cleared, so a delayed removal for an older update cannot clear a newer post that reused the same notification key.

## 3. Shade expansion methods

The APK declares these methods on `com.android.systemui.shade.NotificationPanelViewController`:

```text
Lcom/android/systemui/shade/NotificationPanelViewController;->setExpandedFraction(F)V
Lcom/android/systemui/shade/NotificationPanelViewController;->setExpandedHeightInternal(F)V
```

DEX call-site inspection shows the height method is reached from the panel touch handler, height animation callback, and `setExpandedHeight(F)V`. The fraction method is reached from global-layout and collapse/AOD paths. The module observes both values, combines them into collapsed/expanded state, and posts a UI visibility update only when the boolean state crosses its boundary. It does not post a `View` callback for every animated height frame.

This mapping is intended to hide the card when the notification/Quick Settings shade is collapsed, even if the root view itself remains attached. Exact Quick Settings routing must still be checked on the target device.

## 4. v0.6.1 event, race, and lifecycle handling

The notification callback only validates ranking, reads the already-posted notification reference and obtains the key/package/post time. Bundle parsing, lazy unparcel work, application label/icon lookup, MessagingStyle parsing, and provider IPC are deferred to a bounded worker pool (two workers, two queued tasks). Requests carry `(notification key, post time, generation)` tokens; only the active token may update the UI.

If a notification is received before the shade root attaches, the module retains only the newest pending notification reference and placeholder card state. The verified root attach callback replays that pending item using the attached SystemUI context. A newer notification replaces it; a matching removal clears it. This avoids silently dropping messages received while the shade is closed or before root attachment.

The UI state machine is:

```text
GREETING -> PROCESSING -> READY | ERROR -> GREETING
```

The notification state hides the greeting, schedule/context copy, and mascot. It does not place them beside or behind the notification pill inside the Fluid AI card. Matching notification removal returns to greeting; an unrelated/older removal does not.

## 5. Notification content and lock-screen privacy

- On API 30+, current and historic MessagingStyle bundle arrays are combined and decoded using `Notification.MessagingStyle.Message.getMessagesFromBundleArray(...)`; the most recent 25 visible messages are considered.
- On API 26–29, the API-30-only parser is not called. Notification-provided MessagingStyle Bundles are read through their text/sender fields, then standard title, BigText, Inbox lines, summary, and ticker fallback are used.
- The message payload is bounded to 4,000 characters before provider IPC.
- While keyguard is locked, a non-public notification is decoded only from its publisher-supplied `publicVersion`; if absent, it is skipped. When unlocked, visible notification extras are considered regardless of SECRET visibility.
- No private app chat database, media, attachments, deleted messages, custom RemoteViews scraping, or hidden application data is read.

## 6. v0.6.1 BYOK and extraction pipeline

The regular module app stores provider, HTTPS endpoint, model and cloud-consent setting in private preferences. The API key is encrypted with AES-GCM using a key held by Android Keystore. Cloud analysis defaults to off. An exported `ContentProvider` accepts only the intended calls and verifies that the Binder caller UID owns `com.android.systemui`; the key is decrypted and used in the module app process, and the structured result—not the key—is returned to SystemUI.

The AI user context includes:

- source app/package, notification title, sender, conversation title and visible message text;
- Android notification post timestamp;
- current device-local `ZonedDateTime`, timezone ID, UTC offset and locale.

The OpenAI strict-output request schema omits unsupported `uniqueItems`; duplicate recommended actions are rejected by the local Kotlin validator. The extracted natural-language summary is also displayed in the notification detail panel.

The strict JSON contract contains actionable status, intent, title, summary, local date/time, time precision, relative/ambiguous and confirmation flags, location, people/sender, duration, up to 24 arbitrary labelled detail pairs, recommended actions, optional quick-reply hint, and confidence. The prompt explicitly asks for agenda/purpose, quantities, cost/currency, payment, items to bring/buy, deadline, contact details, transport, links, booking/reference numbers, recurrence and constraints. Relative or inferred values require user review; non-exact time is not silently converted into an exact reminder.

Requests require HTTPS, reject URL credentials/fragments, disable redirects, validate API key header characters, use connect/read timeouts, and cap responses. Auth, rate-limit, timeout, offline, malformed-JSON, endpoint and provider failures are represented as stable errors. The original Android notification remains untouched on all failure paths.

## 7. User-confirmed device actions

| Action | Result | Safety boundary |
|---|---|---|
| Map | Opens a geo-search chooser for the extracted location | Does not silently start navigation |
| Schedule | Opens the installed Calendar app | Does not read private calendar data |
| Add event | Opens a prefilled Calendar insert form | No direct calendar write; user reviews/saves in the calendar app |
| Reminder | Opens Alarm UI only for a future, exact, same-local-day time | No silent alarm creation; ambiguous/future-day reminders are withheld |
| Copy reply | Copies suggested response text | Does not send a message |
| Save details/task/place | Stores the full extraction locally (up to 100 items) | User tap required; same source notification key is upserted and identical content is fingerprint-deduplicated |

The task/place store is a module-private saved-details list encrypted with a separate AES-GCM Android Keystore key, not a direct write to a third-party task manager or a dedicated system contacts/places database. Calendar and alarm operations are user-confirmed intents/forms, not background writes.

## 8. Fluid motion and performance measures

The v0.3 motion implementation remains in `GlassCardView.kt`:

- Cached frosted-glass gradients, diagonal white/cyan sheen, and edge glow.
- One visible-only ambient animator drives glass movement and the greeting mascot phase.
- The blue mascot uses a cached 72-point path and precomputed angular harmonics; it is animated only in greeting state.
- Notification pill and detail panel transitions are interruptible and settle into explicit stable states.
- Shader, Matrix, Paint, Path, gradients and trigonometric tables are reused; no per-frame `RenderEffect` or `Paint`/`Path` allocation is performed.
- Animators stop or settle when the root/card is detached, hidden, collapsed, or system animation scale disables motion.
- Action chips are debounced, and delayed reset callbacks are removed on detach.

These are source-level performance measures, not a measured FPS guarantee. The previous System UI ANR cannot be attributed to this module from a screenshot alone; target-device profiling remains required.

## 9. Verification matrix

| Check | Result |
|---|---|
| Uploaded APK available and SHA-256 recorded | Passed |
| Five DEX files enumerated | Passed |
| Root class/superclass and lifecycle descriptors matched | Passed |
| Notification posted/removed callback descriptors matched | Passed |
| Ranking acceptance path inspected | Passed |
| Both panel expansion descriptors and listed call paths matched | Passed |
| Module source uses matching argument types in Xposed hook declarations | Source checked |
| API 30 MessagingStyle parser is version-guarded | Source checked |
| API 26-compatible `ContentResolver.call(Uri, ...)` is used | Source checked |
| Pending-before-root-attach path implemented | Source checked; device validation pending |
| Gradle/Android APK compilation | Not performed: Android SDK/Gradle unavailable in authoring environment |
| LSPosed hook resolution and SystemUI runtime | Not performed: no connected target device |
| FPS/ANR profiling | Not performed: requires target device |
