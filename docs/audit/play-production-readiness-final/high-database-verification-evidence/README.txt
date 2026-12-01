Phase 2 actual local evidence. Hosted/provider/native-device verification was not performed.
commands.json lists task driver invocations/exits and leaf results files.
Each leaf results.json retains exact child command arrays and original exits.
All original failed runs remain; passing reruns have distinct directories.
Paths in logs may refer to the original private /tmp workspace, also retained without DB data.
source-inputs/ freezes final changed inputs. final-review-manifest.json freezes local contracts.
replay-verified/ has 98 original migration records; replay-acceptance/ has all 100 final records.
prepared-acceptance/sql/ holds original, uninstrumented rollback suite execution.
assertions-counted-final/ and counted-inputs-final/ hold evidence-only instrumented copies:
every original ASSERT remains, followed by a temporary successful-execution counter.
The counter prints before ROLLBACK, includes loop iterations and excludes exception traps.
Original suites also pass independently. These counts are real executions, not source counts.
full-acceptance/full.log contains the complete final integrated output, including real races.
sql-all-acceptance/ retains individual commands, exits and outputs for all 41 direct SQL suites.
regression-original/ retains 232 commands: 230 passed; two sandbox subprocess errors.
environment-reruns/ retains successful reruns plus the original inherited-port guard-test failure.
guards-acceptance/ retains final 18/18 guards, including both concurrency entrypoints.
cleanup-complete/ certifies private server stopped, data/credential/socket removed.
No generated local password, database directory, raw server log, app env file or provider secret is included.
