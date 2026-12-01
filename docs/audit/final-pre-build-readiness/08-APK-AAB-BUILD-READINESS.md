# APK/AAB and native build readiness

| Dimension | Verdict | Reason |
|---|---|---|
| Generic internal testing APK | CONDITIONAL GO for an authorized attempt | `preview` is an APK/internal profile; no demonstrated compiler fix needed. Native compilation/current signing not executed. |
| Play internal/closed-testing AAB | CONDITIONAL technical build, NO-GO for accepted checkout | `play-billing-testing` is standalone and currently hard-held; it cannot be used to claim production purchase acceptance. |
| Production Play AAB compilation | CONDITIONAL GO for an authorized validation attempt | Exact production profile exists and native versions align locally. Backend/catalog failures do not themselves prevent byte generation. |
| Qualified final production AAB | NO-GO | Eligible versionCode, upload certificate agreement, exact builder inputs/approval, actual cloud/native build and artifact verification missing. |
| Native compilation/device installation | UNVERIFIED currently | No new Gradle build or device installation. Build-input test and ADB inspection encounter sandbox EPERM. |
| Signing/versioning | UNVERIFIED G02 | Remote version source, no automatic increment. Do not assume18 is unused or existing credential is registered. |

## Verified inputs and limitations

Package `in.medveda.app`, app version1.2.3; Expo57.0.34, RN0.86.3, React19.2.3; pinned expo-iap3.4.4. All32 dependencies checked against installed Expo native catalog ranges/lock versions match. Native template/RN versions indicate target/compile36, min24, NDK27.1, AGP8.12 and Kotlin2.1.20. Local JDK21 is present; builder/JDK/Gradle/native compatibility still needs the actual build. Deno and TypeScript compilation do not compile Kotlin/C++.

`app.config.js` configures minification/resource shrinking, optimized ProGuard plugin, no cleartext, no backup, blocked broad storage permissions, intended deep links, matching Firebase validation and distinct runtime IDs. `play-billing-production`: store/app-bundle, production environment/channel, remote credentials, autoIncrementfalse, providerplay, exact production backend, runtime `1.2.3-standard-play-production-v1`, OTA disabled. `.easignore` includes source/assets/public Firebase config and excludes credentials, env files, docs, native build output and dependencies.

`prepare-play-native.cjs` only enables native IAP autolinking on an exact Play profile with `EAS_BUILD=true` on the cloud builder; default local autolinking excludes IAP to preserve non-Play binaries. Do not recommend `--local` as an equivalent production build or alter that hook. The exact build-input self-test failed twice on Node `spawnSync EPERM`; a prior report also records escalation was needed for subprocess execution. This is an environment limitation, not demonstrated native compilation breakage. No test was edited/weakened.

## Approval-dependent commands — NOT EXECUTED

Run from `/home/ganeshp8545/AyurPulse/mobile-app`:

```bash
EAS_NO_VCS=1 EAS_PROJECT_ROOT=/home/ganeshp8545/AyurPulse/mobile-app eas build --platform android --profile preview --non-interactive --no-wait
```

This generic APK uses the production backend and default non-Play Razorpay route. It authorizes no live checkout. For separately approved isolated Razorpay payment QA, select the existing `razorpay-internal-test` profile only after its Firebase/test-account prerequisites are verified.

```bash
EAS_NO_VCS=1 EAS_PROJECT_ROOT=/home/ganeshp8545/AyurPulse/mobile-app eas build --platform android --profile play-billing-production --non-interactive --no-wait
```

This consumes remote build resources and existing remote signing credentials; owner approval, account/plan and spending bounds remain required. No auto-submit, upgrade, signing/key change or implicit retry. EAS returns a build ID/download URL; **no new local artifact location is known**. Download the approved result to an owner-chosen path and record that actual path. Do not invent a final output filename.

## Existing artifacts

Only the knownv17AAB and oldv13AAB were found under build/mobile-app outside dependencies. Current recheck of `build/medveda-remediation-20261126/MedVeda-1.2.3-17-remediation.aab`:85,401,676bytes; SHA256 `a96195c247bb9c727c9f1d8f461e0fae3721737880ae114e6412b20cdd2b4e94`; ZIP integrity valid,108 native library entries. This is a **stale standalone testing artifact**, not production source/route evidence. Hash identity permits retention of earlier API36/min24/Billing8.3.0/signature/R8/54ELF64 alignment observations; these were not newly recomputed here. Registered upload-certificate match remains unknown.

## Before and after build

Before an approved candidate: freeze dirty-tree source/lock/config inputs, verify app-only upload scope, production profile/package/backend, public env values/Firebase file, eligible versionCode and exact upload signer. No source compiler fix is established; PB-01 concerns verification. Backend/catalog must be resolved before release acceptance, not mislabeled as Kotlin/Metro prerequisites.

After the exact AAB exists: inspect SHA256/size/provenance, signature/upload-vs-app-signing certificate identity, effective package/version/API/minSDK, actual supported Billing Library, permissions/debug/test exclusions, production env/route/OTA, R8/resources, ABI/native ELF alignment and generated-APK ZIP alignment. Current artifact is required; old16KB results do not certify new libraries. Then G03/G04/G05/G06/G12 on approved devices/identities/Play distribution. No final APK/AAB was generated in this audit.
