# Remediation evidence harnesses

These scripts are synthetic verification artifacts, not production operations or deployment instructions. No customer records or credentials are needed. All execution was through the lead because child specialists lacked filesystem/terminal access.

The final disposable PostgreSQL 17 fixture was created by `prepare-disposable.py`: a new private `/tmp/medveda-referral-disposable-*` cluster, no TCP listener, repository Supabase auth/storage/cron stand-ins, all 103 existing migrations and repository seed. `sql/instance.json` records its identity and stop state. This is separate from the owner's existing local and hosted databases. Never redirect these harnesses to either. A new prepare run replaces metadata with a new synthetic fixture; do not run multiple prepare scripts concurrently.

Final runners:

- `referral-run-sql.py`: 27 existing SQL/concurrency groups, fresh clone per group.
- `referral-deep-synthetic.py`: 21 financial rows and eight original concurrent/eligibility/code cases.
- `referral-extra-synthetic.py`: all eight refund lifecycle cases, two default attribution race cases, two nine-session reversal races. Unlike the original audit's interrupted runner, it executes both providers freshly and imports no historical results.
- `boundary-security.py`: ten additional ordering, attribution, rollback, timeout and authorization groups. Its four order controls are serial, not race-safety proof.
- `ref03-lock-order-probe.py`: rejected buyer-only candidate applied to a temporary clone, deterministic deadlocks with unchanged settlement, then clone dropped. Never install that candidate in an application database. Four probes were executed and retained before the environment restart.
- `capture-catalog.py`: read-only synthetic isolation/constraint/trigger/index metadata.
- `referral-run-node.py`, `referral-run-deno.py`: original mandatory command sets. Node network blocked by preload; Deno cached-only with no network permission.
- `referral-independent-node.cjs`: original 11 client scenarios adapted to new owner/provider dependencies and measured Play offer predicate. Original audit harness remains unchanged.
- `run-final-local.py`: eight supplementary Node commands and no-emit TypeScript check.
- `stop-disposable.py`: stops only the recorded private synthetic cluster.

`setup-template.py` is retained first-attempt provenance for the original now-removed synthetic instance; it is not the final setup procedure. Initial timeouts, missing mock and socket/restart limitations are disclosed in the reports. No failed attempt is counted as a passing final test. Financial SQL assertions are unchanged.

`write-reports.py` verifies machine result counts and source fingerprints, then produces the nine requested reports. `artifact-sha256.json` inventories retained evidence and reports, excluding itself.
