"""Replace only this execution's live report section, preserving prior reports."""
from pathlib import Path
import json
import re

evidence = Path(__file__).resolve().parent
report = evidence.parents[1] / 'FINAL-RELEASE-REPORT.md'
r = json.loads((evidence / 'final-artifact-verification.json').read_text())
b = json.loads((evidence / 'build-latest.json').read_text())['build']
inspector = json.loads((evidence / 'production-bundle-inspection.json').read_text())
assert r['status'] == 'PASS' and r['build_invocations'] == 1
certificate = ':'.join(r['certificate_sha256'][i:i+2].upper() for i in range(0,64,2))
prefix = 'evidence/post-cleanup-aab/'
section = f'''<!-- POST-CLEANUP-AAB-CURRENT-START -->
## Completed single post-cleanup validation build — 1 December 2026 UTC

**Build FINISHED. Static artifact inspection PASS. Validation-only. Merchant Account NOT READY. Public production NO-GO. Unauthorized production changes ZERO.**

The owner's fresh approval accepted the completed cleanup and authorized exactly one signed AAB from the [post-cleanup 494-input freeze](evidence/pre-aab-cleanup/release-inputs.cleaned.json). Exactly one approved EAS build command ran; it exited 0. The build completed on **30 November 2026 at 20:35:41 UTC**. Artifact inspection and this report were completed on 1 December. This section supersedes every older pending-build/approval/artifact statement retained below.

| Release result | Actual evidence |
| --- | --- |
| EAS build ID | `{b['id']}` |
| EAS build and logs | [Open the actual successful build](https://expo.dev/accounts/ganeshp0305/projects/ayurpulse/builds/{b['id']}) |
| New artifact download | [Download the newly built signed AAB]({r['artifact']['download_url']}) |
| Local AAB | [MedVeda-v1.3.0-18-production.aab](../../../build/final-production/MedVeda-v1.3.0-18-production.aab) |
| Actual size | **{r['artifact']['bytes']:,} bytes ({r['artifact']['bytes']/1048576:.2f} MiB)** |
| Artifact SHA256 | `{r['artifact']['sha256']}` |
| Actual package / versionName / versionCode | **`in.medveda.app` / `1.3.0` / `18`**, verified in the actual bundle manifest and generated APK |
| Account / EAS project | `ganeshp0305`, Owner; `@ganeshp0305/ayurpulse`; ID `2d642c70-8ec1-4d7b-a388-2f2f99e8a8df` |
| Build profile | `play-billing-production`; existing remote credentials; remote version source; auto-increment false |
| Actual signing certificate SHA256 | **`{certificate}`**; matches the existing default EAS identity and owner's accepted registered Upload key evidence |
| Signing verification | Jarsigner `jar verified`; independent `JarFile` digest/signature verification of **1,348 payload entries**, zero unsigned payloads, zero duplicate entries; all payload signers match the pinned certificate |
| Build command count / automatic retries | **1 / 0**; no second build, credential replacement, remote version setter, Play upload/submission/publication or OTA update |
| Preserved inputs | All **494** cleaned frozen inputs, all **104** migrations and all **65** inventoried backend files still match their accepted hashes; drift ZERO |

### Preflight, compilation and execution evidence

The [mandatory preflight]({prefix}mandatory-preflight.json) passed local upload eligibility/count, every source hash/size, effective production configuration, remote **1.3.0 (18)**, existing public signing fingerprint, authenticated account/project, conflicting-build check, environment metadata and free Android quota. The approved command ran unchanged with `--freeze-credentials --non-interactive --no-wait`; the [actual invocation result]({prefix}build-invocation-result.json) and [command log]({prefix}build-start.log) retain its single invocation and returned build ID.

- Frozen count/bytes: **494 / 6,887,072**. Aggregate SHA256: `d4e11bca77a4e4506071aeec22dd272ecb2c11ad4b712705234a845bbd3ac124`.
- New manifest file SHA256: `739af680a79675dd39ea7b43dceb3490d73a41fc85a31943b4f0540b03bcc8b7`. The superseded original manifest was not used or rewritten.
- Resolved production configuration SHA256: `3b613cbdc958c4433e482a09744a561a670abf956ab66c491369bcd625356c37`, unchanged.
- Before build: **Android 11/15 used, four remaining**, with zero build charges. The raw November metric contains a count-one zero-cost overage entry; no paid overage was incurred.
- Cloud Metro bundled **2,954 modules** and wrote the release JS bundle/source map; Gradle reported **`BUILD SUCCESSFUL in 15m 34s`**. Actual Hermes bytecode is present in the new AAB. Successful cloud compilation resolves the build's JS/native compilation uncertainty; it does not prove the historical local export timeout's cause or turn that local attempt into a pass.
- EAS automatically created the profile's previously absent `play-billing-production` channel and branch during its normal build setup. **No OTA update was published.** The actual artifact has updates disabled.

The [local preflight]({prefix}local-preflight.json), [remote public evidence]({prefix}network-preflight/eas-public-current.json), [post-upload source verification]({prefix}source-after-upload.json), [terminal build state]({prefix}build-latest.json), [complete cloud-log manifest]({prefix}cloud-log-manifest.json) and [decoded cloud log]({prefix}cloud-logs/000.decoded.log) are retained. Initial sandbox DNS failures were resolved through network-enabled read-only checks. The broader CLI usage request produced no usable JSON; the successful focused build-quota queries supply the actual quota/cost evidence. The initial artifact request returned 403; a standard HTTP client header successfully retrieved this exact build's artifact. No build was retried. Exclusive local file creation preserved every historical AAB.

### Actual artifact inspection

| Check | Actual result and evidence |
| --- | --- |
| AAB integrity / bundletool | ZIP CRC integrity PASS; official bundletool 1.18.3 `validate` exit 0; [validation log]({prefix}bundletool-validation.log) |
| Existing production Android inspector | **PASS**, using `--play-production --expect-optimized --min-version-code 17`, plus exact code-18 assertions; [inspector results]({prefix}production-bundle-inspection.json) |
| Manifest / SDK / permissions | Package/version/code exact; **minimum SDK 24, target SDK 36**; {len(r['identity']['permissions'])} reviewed permissions accepted by the existing allowlist, including `com.android.vending.BILLING`; no debuggable/test-only flag, cleartext traffic or backup enablement; full [actual manifest]({prefix}manifest.xml) |
| Google Play Billing | **8.3.0** in actual Android manifest metadata; Billing dependency metadata and 65 mapped Billing classes present; runtime purchase/receipt acceptance remains open |
| Native ABI support | **arm64-v8a, armeabi-v7a, x86, x86_64**; **108** packaged native libraries |
| ELF / applicable 16 KB static compatibility | **PASS** for all **54** applicable 64-bit libraries: PT_LOAD alignment and file/virtual-address congruence checked; 32-bit measurements retained; [complete measurements]({prefix}native-artifact-measurements.json) |
| Bundle / generated APK ZIP alignment | Bundle requests **`PAGE_ALIGNMENT_16K`** and uncompressed native libraries. Generated unsigned universal inspection APK passes **`zipalign -c -P 16 -v 4`**, and independent ZIP-offset measurements pass for all **108** native libraries; [APK results]({prefix}generated-apk-inspection.json), [zipalign log]({prefix}zipalign-16kb.log). No inspection APK was installed or signed with production credentials. |
| R8 release optimization | **PASS**: R8 **8.12.14** metadata enables optimization, shrinking and obfuscation, debug mode false; **7,521 / 8,877** mapped classes renamed. Exact mapping retained, SHA256 `{r['r8']['mapping_sha256']}`; [R8 metadata]({prefix}r8/r8.json), [mapping]({prefix}r8/mapping.txt) |
| Production provider routing | Actual embedded Expo configuration selects **play / google-play-production / production / play-billing-production**; compiled Hermes bundle contains the approved production backend URL; frozen provider guards preserved; [embedded config]({prefix}embedded-app.config.json). Static routing evidence does not certify a live checkout. |
| Test-only configuration exclusion | Production identity/runtime/profile confirmed; no active non-Play test environment, staging identity, debug/test-only manifest flag, alternative-billing acceptance flag or test asset paths; disabled compatibility branches are not misrepresented as absent source code |
| Firebase association | Actual generated APK resource values match the frozen `google-services.json`: project **medveda-9c1fe**, sender **653674739513**, Android app **1:653674739513:android:070f9f5b2ad42c2ec39ae8**, production package and storage bucket; [resource dump]({prefix}apk-resources.log) |
| OTA-disabled behavior | Actual embedded config `updates.enabled=false`; manifest `expo.modules.updates.ENABLED=false`; packaged runtime **1.3.0-standard-play-production-v1** matches. URL/channel metadata remains present, with updates disabled. Device network behavior remains an acceptance gate. |

The [combined final verification]({prefix}final-artifact-verification.json) reconciles all results, original AAB hash/size, current preservation hashes and both quota periods. The [core command record]({prefix}core-inspection-commands.json), [actual certificate]({prefix}signing-certificate.log), [jarsigner log]({prefix}jarsigner-verification.log), [per-payload signature proof]({prefix}payload-signature-verification.json), and [portable tool provenance]({prefix}inspection-tools.json) are retained. The [Android zipalign documentation](https://developer.android.com/tools/zipalign) and [16 KB compatibility guidance](https://developer.android.com/guide/practices/page-sizes) describe the static alignment checks; real 16 KB device execution was not performed.

**Observed signing-tool warnings:** the accepted upload certificate is self-signed and has no public PKIX trust chain; the JAR signature has no timestamp; ZIP POSIX attributes are outside signature coverage. Jarsigner also reports streaming-order inconsistencies because `META-INF/MANIFEST.MF` is the last of 1,351 ZIP entries (zero-based index 1,350). These warnings are retained, not suppressed. Direct verifying `JarFile` reads independently validated every one of the 1,348 non-signature payload entries against the approved certificate, with zero unsigned/duplicate payloads. Bundletool validation passed. **No archive reorder, re-signing or artifact modification was performed.** Seven deprecated Android window-method references remain an observed static inspector finding; they do not identify runtime call sites or establish device acceptance.

### Quota and remaining acceptance gates

Immediately after completion, the [30 November quota]({prefix}network-final/eas-build-quota-focused.json) was **12/15 Android builds used, three remaining**, total build charges **0 cents**. At **03:58 UTC on 1 December**, the [fresh completion quota]({prefix}network-completion/eas-build-quota-focused.json) confirms the new **1 December–1 January** billing period: **0/15 Android builds used, 15 remaining; 0/30 total used; zero overage entries and zero build charges**. This billing reset authorizes no additional build.

**Remaining production gates:** PB-02 legacy transition; PB-03 genuine active Notes/PDF association; REF-03 operational deployment readiness; PLAY-ANALYTICS, RECOVERY-LEASE, WORKER-RETRY, SEC-TOKEN and SEC-ADMIN P2 dispositions; Merchant Account readiness; authorized physical-device/account/content/security/privacy acceptance, including a real 16 KB environment; applicable Console listing/testing/reviewer/data-safety/account-deletion requirements; genuine purchase/receipt verification/consumption/pending/restart/duplicate/refund/reconciliation acceptance. Static artifact inspection closes the artifact build/inspection gate only. Device acceptance was **NOT EXECUTED**. No production or purchase acceptance is inferred from build success.

**Final execution verdict:** exactly one signed MedVeda **1.3.0 (18)** validation AAB built and statically verified. Source cleanup and completed audits/regressions were accepted without repetition. Application/source/configuration/UI/Razorpay/payment/Wallet/Referral/migration changes during this execution: **ZERO**. Production database operations, backend deployments, provider operations, backup work, credential replacement, paid overage, automatic build retries, Google Play submission/publication and unauthorized production changes: **ZERO**. **Public production remains NO-GO.**
<!-- POST-CLEANUP-AAB-CURRENT-END -->'''
text = report.read_text()
updated, count = re.subn(r'<!-- POST-CLEANUP-AAB-CURRENT-START -->.*?<!-- POST-CLEANUP-AAB-CURRENT-END -->', lambda _: section, text, count=1, flags=re.S)
assert count == 1
report.write_text(updated)
print(str(report))
