# APK/AAB build preparation

**Local profile/upload/native-inclusion inputs PASS. Exact compiler/builder/signing/version eligibility NOT VERIFIED; build authorization BLOCKED.** The Merchant Account is not a generic compiler prerequisite. No EAS account/build/version/signing command was run and no final artifact was generated.

App version `1.2.3`, package `in.medveda.app`, local config versionCode `unset` is not proof of the latest remote/used or an unused code. EAS appVersionSource is remote, Play autoIncrementfalse and credentialsSource remote. Highest used code and registered upload-certificate agreement require owner evidence; the question was requested asynchronously and no answer has been supplied. No guessed increment/key change.

Installed declared Expo `~57.0.34`, RN `0.86.3`, React `19.2.3`, expo-iap `3.4.4`. Retained installed catalog compatibility covers32dependencies; lock/native/config files remain unchanged. Source/template intent: min24,target/compile36, NDK27.1,AGP8.12,Kotlin2.1.20 and local JDK21. Actual cloud JDK/Gradle/NDK/compiler/library resolution and 16KB alignment require the generated build; retained v17Billing8.3.0 is not a new artifact assertion.

Both Play profiles pass required-source/assets/Firebase/package checks, upload exclusions, pinned IAP and cloud-only native inclusion. `prepare-play-native.cjs` enables IAP only on the exact EAS cloud Play builder; local default excludes it to preserve non-Play binaries. Do not substitute --local or change the hook. Release intent includes R8/resource shrinking, no cleartext/backup, blocked broad storage, distinct runtime and OTAoff for Play. No final merged native manifest is claimed.

Preview: internal APK, production Supabase backend, default non-Play Razorpay route. It is not an isolated payment sandbox. Production Play: store AAB, production environment/channel, providerplay, distributiongoogle-play-production, runtime`1.2.3-standard-play-production-v1`, OTAoff. `production` and `internal-testing` are Razorpay profiles; standalone`play-billing-testing` is hard-held, not production purchase acceptance.

From `/home/ganeshp8545/AyurPulse/mobile-app`, after separate concrete approval only:

```bash
EAS_NO_VCS=1 EAS_PROJECT_ROOT=/home/ganeshp8545/AyurPulse/mobile-app eas build --platform android --profile preview --non-interactive --no-wait
```

```bash
EAS_NO_VCS=1 EAS_PROJECT_ROOT=/home/ganeshp8545/AyurPulse/mobile-app eas build --platform android --profile play-billing-production --non-interactive --no-wait
```

Authorize exactly one chosen profile/build, current source/dependency freeze, existing approved signing identity, explicit versionCode intent, account/quota/cost ceiling. No automatic retry/paid overage/signing change/upload/auto-submit. Backend/catalog acceptance may remain open for an explicitly approved validation build; output must not be labeled release-qualified while gates remain.

No current final artifact path/buildID/hash exists. The old versionCode17 standalone test AAB remains historical (`a96195c247bb9c727c9f1d8f461e0fae3721737880ae114e6412b20cdd2b4e94`) and must not be reused as final. After successful build, record actual ID/path/SHA256; match upload certificate with registered signer separately from Play app-signing certificate; inspect package/version/code/min/targetSDK/Billing/permissions/debuggable/testcode/productionroute/Firebase/OTA/R8; validate AAB; inspect ABI/ELF and generatedAPK ZIP/16KB alignment and installability. Then approved device/provider acceptance on that exact artifact. Existing inspector supports `--play-production`; supply actual bundle/manifest/release-config and retain its report. A fixture PASS is not artifact acceptance.
