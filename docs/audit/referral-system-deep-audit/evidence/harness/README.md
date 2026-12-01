# Retained audit harnesses

These files record this audit's executable synthetic verification. They are evidence, not a production setup or migration workflow. They use absolute repository and /tmp audit paths and require a separately prepared disposable schema clone. The original audit instance is stopped.

The lead exported only the running local public schema. No customer records or settings rows were copied. Auth/storage/cron stand-ins and explicit source-defined synthetic singleton defaults were supplied. No migration files were applied. Public ACLs were restored after clearing the stand-in defaults.

`referral-deep-synthetic.py` contains the 21-price/provider matrix, duplicate/mixed-provider/attribution/maturity/expiry/registration probes. `referral-extra-synthetic.py` resumes the eight refund lifecycle cases and additional races; the initial four Razorpay results are retained in its first-attempt input. Network mocks are enforced by `referral-node-network-guard.cjs`; Deno receives no network permission. No hosted/provider credentials are loaded.

The supplementary visibility script retained here is the executed version, including its disclosed admin summary-filter instrumentation error. Its first two output-only copies expose 84 passing rows. Original admin MFA output already exposes its 23 passing cases and is used by the final index. Do not treat the erroneous supplementary summary as a product failure. See the test report.

Do not point these scripts at the running local stack or a hosted database. Do not rerun schema preparation against customer data. Temporary setup failures and timeout attempts are preserved separately. No script authorizes fixes, deployment, worker activation, price changes or financial writes outside disposable fixtures.
