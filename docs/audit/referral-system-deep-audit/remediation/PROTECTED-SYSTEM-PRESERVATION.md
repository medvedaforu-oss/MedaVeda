# Protected-system preservation

Date: 29 November 2026 UTC. Narrow local remediation of REF-01/02/03 only. Production configuration and native/provider acceptance remain unverified. No hosted operations or final builds.

**No protected implementation or production changes.** Before/after SHA256 covers 987 existing source/configuration files: 970 unchanged, 17 narrow client/test edits, zero deleted. Nine implementation files plus eight existing test adapters changed; two new test scripts were added. Exact files are in [the changed-files report](EXACT-CHANGED-FILES.md).

| Protected category | Fingerprints checked | Changes |
|---|---:|---:|
| migrations | 103 | 0 |
| edge_functions | 65 | 0 |
| supabase_tests_and_support | 196 | 0 |
| admin_implementation | 127 | 0 |
| website | 89 | 0 |

All 38 selected effective database function bodies and ACLs match the prior audit exactly: [function comparison](evidence/function-preservation.json). Razorpay checkout, capture verification, webhook, compensation, settlement and refund functions are unchanged. Wallet calculation/redemption/expiry/maturity/reversal implementation and reward/discount formulas are unchanged. No settlement helper, grant, RLS policy, index or trigger was changed in repository implementation.

All 103 pre-existing migration files retain their exact initial SHA256, including owner-prepared untracked Play/privacy/worker/security migrations. No new migration exists. Build/package configuration, lockfile, payment-provider selector, Supabase settings and website prices/content are unchanged. All source-defined financial configuration values remain unchanged. Tests changed only at the client adapter/assertion integration points listed in the exact-files report; all 196 existing Supabase test/support files remain identical.

[Before](evidence/before-sha256.json), [after](evidence/after-sha256.json), [machine comparison](evidence/source-preservation.json), [owner working-tree baseline](evidence/before-git-status.txt). The owner tree already contained extensive changes; no checkout, reset, cleanup, reformat or replacement of that work occurred. Fingerprints were captured without making source backups.

Synthetic DB writes are confined to guarded /tmp Unix-socket databases with disposable names. They contain repository-generated users/products/orders/ledger fixtures only. A rejected Referral RPC candidate ran only in a temporary clone that was dropped. The final template replayed 103 existing migrations; this did not touch any owner's existing local or hosted schema, migration ledger, settings or financial records. Customer records and credentials were not retrieved.

| Operation | Count/status |
|---|---|
| Unauthorized financial DML outside disposable fixtures | ZERO |
| Production queries or settings changes | ZERO |
| Hosted/owner-local migrations | ZERO |
| Edge deployments/worker activations | ZERO / ZERO |
| Live purchases/refunds/customer balance adjustments | ZERO |
| Backups/backfills/historical eligibility repairs | ZERO |
| Final APK/AAB builds | ZERO |
| Unauthorized production changes | **ZERO** |

No shared database contract change ships. Both providers keep their original financial dependencies and their unresolved REF-03 eligibility race. The candidate's shared-lock impact is documented separately and is explicitly rejected.

Documentation prerequisites were checked via [Supabase changelog](https://supabase.com/changelog.md), [database function documentation](https://supabase.com/docs/guides/database/functions), and the repository-required [Expo v57 reference](https://docs.expo.dev/versions/v57.0.0/). These public documentation reads were not hosted project operations.
