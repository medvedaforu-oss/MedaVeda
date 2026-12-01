# Exact session changes

The repository was already extensively dirty. These are changes against captured entry hashes, not against HEAD; all prior owner changes are retained.

| Existing path | Before SHA256 | After SHA256 |
| --- | --- | --- |
| docs/audit/play-production-readiness-final/day-2-evidence/play-remediation-manifest.json | 1326041d95ab940aae8210d14521cab9acf8bb97e7a295a0e9e42935bda2ccaf | fb6193238414bc24d34bc0cff59067be9ddc5be864440321ed78e90e76d9dd34 |
| supabase/tests/__pycache__/run-play-lane-checks.cpython-313.pyc | dede48e2ffcb513faa048e5239682b1225478212ad3ba9c0addfc19aa7458de3 | be1994cb6250770879d1129eda1d6846d4a6f7d7bba3324041f3a20527c4697f |
| supabase/tests/run-play-lane-checks.py | d6620fe1a3130f574ab30c2a1e87224dae6e12293dab4bba606b067c2bc9efad | fa43e49b70098d90f8c8b57d90bf67d62489c58642fd28815131912d2dd16670 |
| mobile-app/docs/play-billing-20261123/DEPLOYMENT.md | aac85e54c7f01730aff4e7ef82c423b2ce62f1475d29340ee29aeb8d3ade0ac0 | 9702ebc48b3396784412fd89aa40c9978fbb0e23ab241aa62ee48705d4e645b3 |
| mobile-app/src/services/authState.ts | abba5df78a11730a28e2d06ea1360ddf0861776374acfb2bfb0589f27ec9f927 | 1d657356d665cca24fa02e935fb03f1d97175d8045b438fb0a9aef80daa48f0a |
| supabase/DEPLOY_ORDER.md | 5c6527391569b057aac3ef552085f2199ccaac9a500de80a7e8cecc526b5bb80 | 862dd0f94678d9c6ee63ae2cf64366d74adf3412a123d8589ca92df337e76efe |


`supabase/tests/__pycache__/run-play-lane-checks.cpython-313.pyc` is an incidental regenerated cache from imports, not implementation. It was not deleted. New implementation verification file: `supabase/tests/play_manifest_selection_test.py`. New audit files are confined to this report directory; `evidence/session-source.diff` contains the exact five substantive existing-file diffs plus the new test. `evidence/preservation.json` and `evidence/final-file-inventory.json` identify all report/evidence additions and hashes after final validation.

2933 entry files compared; all other entry files unchanged; no existing file deleted. Original canonical manifest retained before its one-input-hash refresh. No historical migration, approved REF03 file, frozen deployment payload, financial implementation or UI implementation changed. No Git commit/reset/clean/stash was performed.
