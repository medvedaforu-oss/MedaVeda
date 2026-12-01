# Architecture and documentation

Review date: 2026-11-29 UTC. [Documentation inventory](evidence/DOCUMENTATION-INVENTORY.md) and its [structured requirements/index](evidence/documentation-inventory.json) contain paths, purposes, extracted requirements/line numbers, current relevance, implementation references and explicit unknowns/conflicts. No first-party README outside excluded cache/build material was found. `mobile-app/AGENTS.md` requires versioned Expo documentation before writing implementation; no mobile implementation was written.

## Components and communication

| Component | Actual local architecture | Boundaries / dependencies |
|---|---|---|
| Mobile | Expo 57 / React Native 0.86.3 / React 19.2.3, React Navigation native stack; screens → hooks/services → repositories → Supabase | `App.tsx` initializes SQLite/recovery/sync with Retry. Native/web PDF/export implementations differ. Current tsc/lint pass. |
| Admin | React 19, Vite 6, React Router 7; protected routes, services, paginated reads | `am_i_admin()` and server RLS/MFA are authoritative; client routing is not the security boundary. |
| Website | Vercel static HTML from `_src/pages` and shared layout; serverless public Question Paper discovery | Local generated pages agree with disclosures; live hosting/auth redirects not inspected. Root legacy HTML and `github-original-website` are separate historical material, not proof of the active Vercel deployment. |
| Backend | Supabase Auth, PostgREST/RPCs, private Storage, Deno Edge Functions; local SQL migration history | 26 endpoint directories plus PDF validation worker. Service-role client remains server-only. Current cached Deno compilation checks all endpoints. |
| Financial | Razorpay create/verify/webhook/capture → SQL settlement; append-only Wallet with credit-policy/consumption facts; Referral qualification → pending credit | Server prices/ownership, lock order, idempotency and reversal guards. Play shares orders/purchases/payments/first-purchase and reward semantics. |
| Play | Exact distribution/provider config → native IAP adapter/core → authenticated creator/verifier → Google Publisher API → lane-aware SQL entitlement → proof → consume | Catalog worker and consume/reconcile/void jobs use dedicated secrets, leases/backoff and approvals; current deployment and acceptance incomplete. |
| Offline | SQLite download/quiz outbox, account epochs and owner admission, native offline vault and SecureStore session keys | Paid Notes online-only; permitted preview downloads and queued quiz submissions do not imply offline answer keys. |
| Notifications | Expo notification tokens → authenticated backend/admin push, local study reminders | Firebase Android client configuration required; token cleanup/account ownership and runtime permissions need native acceptance. |
| External services | Google Play/FCM, Razorpay, Supabase, Expo services, optional Sentry, intended configured account-email provider, website hosting/Fonts | Source inventory is not runtime processor/account authorization evidence. |

Production project `xbvenkfmesugrbjuufyw`, package `in.medveda.app`. Staging project `nsmsqsogedzohwboripd` has a placeholder key in its profile and is not build-ready without separate valid staging inputs. Production and Razorpay-isolated/Play-testing profiles have distinct distribution/runtime boundaries. Do not switch sales state, financial rules or testing entries to simplify release.

## Documentation contradictions

PB-04 consolidates actual conflicts: `supabase/DEPLOY_ORDER.md` labels the November16 no-IAP/Razorpay release boundary current, but later source has production Play routing. Old November23 standalone deployment instructions describe entitlement grants and versionCode15; current standalone functions/SQL hard-hold shared settlement. An auth cleanup comment describes paid offline Notes, while `secureNotesService.ts:10` and download guards deny them. Current source and newer deployment evidence govern.

Earlier reports calling the shared history/destination RPCs absent are superseded by `continuation/b-shared/result.json`; installed metadata does not close behavioral G05. Historical backup/staging proposals are not renewed requirements: owner backup confirmation remains accepted, and no backup work was performed.

## Coverage honesty

37 Markdown bodies were indexed and selected content/requirements read. All 103 migrations and 26 Edge entrypoints have lexical inventories; selected effective definitions and source contracts were examined. This is not a fresh exhaustive manual line-by-line certification of all first-party code, every historical report, RLS policy or dependency. Unchanged prior static coverage is retained through explicit final-source hash binding, not promoted into newly executed inspection. [file inventory](evidence/file-inventory.json), [migration inventory](evidence/migration-inventory.json), [Edge inventory](evidence/edge-inventory.json), [route inventory](evidence/feature-route-inventory.json).

No architectural redesign is justified by a demonstrated runtime defect. PB-01 is a concrete verifier-path inconsistency; other acceptance gaps require evidence rather than speculative rewrites.
