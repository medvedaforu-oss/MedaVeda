# MedVeda 1.3.0 authorization preflight — not released for execution

30 November 2026 UTC. This is preparation, not owner approval or a ready build request. **No code setter or cloud build has run.** Local JS export remains incomplete; native compilation is unverified. Public production is NO-GO.

Verified inputs:

- Application/package: MedVeda / `in.medveda.app`; local versionName `1.3.0`.
- Project: `@ganeshp0305/ayurpulse`, `2d642c70-8ec1-4d7b-a388-2f2f99e8a8df`.
- Profile/environment/channel: `play-billing-production` / `production` / `play-billing-production`.
- Production route: Play, `google-play-production`, standard production target. Profile public Supabase inputs remain unchanged. Fresh EAS account/project production variable metadata sets are empty.
- Runtime `1.3.0-standard-play-production-v1`; OTA disabled; remote credentials; store AAB; `autoIncrement:false`; remote version source.
- Recorded source freeze: 494 files; aggregate `e939be146429deab862a08082535d68fb8ad9900bb3eae92f90a9ef1d884e1e4`. Recheck immediately before any build.
- Retained resolved-config SHA256 `3b613cbdc958c4433e482a09744a561a670abf956ab66c491369bcd625356c37`; fresh resolution evidence is separate. Do not substitute a config hash for an artifact hash.
- Fresh configuration resolved successfully at 18:05:15 UTC and its Expo object exactly matches the retained config. Final 18:07:21 UTC freeze verifies zero changes to all 494 inputs. Combined environment/Metro/config evidence SHA256: `e24fbf402033a77f9ac0a4c841e411f377dd9b084a0853f3e58d481008d85b4a`.
- Existing EAS default public signing SHA256 `8C:95:98:E4:EA:07:22:BC:D6:F2:69:0B:10:60:B0:01:D9:FF:F6:19:F7:C1:8B:4B:3B:B5:B0:92:A4:CB:F3:00`. Do not regenerate credentials or download private material. Console Upload key registration remains unverified.
- Read-only EAS remote code is 17; proposed 18; actual eligible/approved code is UNKNOWN/NONE. Previous release confirmation 17/1.2.3 does not establish all-track/draft/pending eligibility.
- Current usage record: Android 11/15, four remaining, overage count/cost 0/0 and estimated billing total 0 cents. No slot reservation. Recheck immediately before build; stop if a paid overage would be required.

Release this preflight only after local compilation uncertainty is resolved and dated Console evidence establishes all-track/draft/pending code eligibility and the registered Upload certificate match. If 18 is unavailable, establish the next eligible higher code from complete evidence. Then request **explicit approval for exactly that remote code change**.

After exact-code approval, run from `/home/ganeshp8545/AyurPulse/mobile-app`:

```bash
EAS_NO_VCS=1 EAS_PROJECT_ROOT=/home/ganeshp8545/AyurPulse/mobile-app eas build:version:set --platform android --profile play-billing-production
```

Enter only the approved code at the interactive prompt. Installed CLI exposes neither `--version-code` nor `--non-interactive` on this setter. Stop on any discrepancy. Read back the effective code:

```bash
EAS_NO_VCS=1 EAS_PROJECT_ROOT=/home/ganeshp8545/AyurPulse/mobile-app eas build:version:get --platform android --profile play-billing-production --json --non-interactive
```

Only after matching read-back and refreshed freeze/environment/credentials/quota, present **one exact validation-only build approval request** with those concrete results and the following command. Approval of the setter is not approval of this build:

```bash
cd /home/ganeshp8545/AyurPulse/mobile-app
EAS_NO_VCS=1 EAS_PROJECT_ROOT=/home/ganeshp8545/AyurPulse/mobile-app eas build --platform android --profile play-billing-production --freeze-credentials --non-interactive --no-wait
```

After separate owner approval, execute exactly once. No paid overage, automatic retry, credential replacement, submit, publish, production deployment or provider operation. A failure requires log diagnosis/local verification and another owner approval before any new build. Merchant Account is NOT READY; backend, security, merchant and device acceptance gates remain open. The artifact must remain validation-only.

After successful compilation, download the actual new AAB and preserve build completion/ID, package, versionName 1.3.0, approved code, actual signer, file SHA256/size, manifest/permissions, Billing version, SDKs, ABIs, ELF and generated APK 16 KB alignment, R8 mapping/optimization, production route/test exclusion, Firebase and OTA-disabled evidence. Run bundletool validation and the existing `mobile-app/scripts/inspect-android-bundle.py --play-production` using actual manifest/config inputs and its installed argument syntax. No inspection is claimed without an artifact. Save it as `build/final-production/MedVeda-v1.3.0-<actual-versionCode>-production.aab` and never overwrite historical artifacts.
