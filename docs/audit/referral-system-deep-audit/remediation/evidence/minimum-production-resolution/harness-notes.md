# Harness corrections and expected failures

Only evidence-directory harnesses were edited. Existing implementation, migration and original test files were not changed.

Initial runs excluded from final passing counts:

- Private Unix socket creation denied by sandbox. Initial instance/transcript/server error is retained; the reviewed escalation allowed only the new private disposable cluster with no TCP listener.
- ACL replay attempted `GRANT ... TO ;` for a PUBLIC ACL represented by an empty role name. The harness now maps that entry to PUBLIC. This was not a hosted definition mismatch.
- Adapted financial scripts initially used `Path` without importing that name. Corrected to the already imported `pathlib.Path`.
- Shared transcript code assumed `sys.argv[1]` existed in a directly executed child harness. Corrected only the output filename selector.
- The current recovery suite references `play_order_lane`, absent in the reduced baseline. The reduced fixture copy removes only that column and its literal inputs; assertions remain unchanged. Original suite is untouched.
- An isolation negative control referenced a nonexistent seed referrer. Corrected to a synthetic referrer created before the REPEATABLE READ snapshot.
- Initial separate Play analytics checks shared earlier production order fixtures, so their absolute revenue assertions were not diagnostic. Final Play suites run against a new clean candidate clone; their expected failure at the analytics assertion and success after only the analytics correction are retained in the final transcript.

Expected boundary failures, rather than candidate regressions:

- Original pre-fix stale-eligibility races reproduce their known defect.
- Explicit 100ms guard timeouts and denied role/ownership calls return errors and roll back.
- REPEATABLE READ admits stale attribution in the demonstrated schedule; it remains outside the READ COMMITTED contract.
- A high-entropy 3,840-character purchase receipt exceeds the existing raw btree index limit before the separate digest migration.
- The clean two-Play-migration path fails the existing test-analytics exclusion assertion. Adding only 20261127121000 resolves the unchanged complete suite locally.

No failure was addressed by changing the approved REF-03 SQL, hosted compensation SQL, financial formulas, original expected financial values or production configuration.
