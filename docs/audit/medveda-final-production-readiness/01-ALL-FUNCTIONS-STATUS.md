# All existing functions and acceptance status

PASS below means the named local verification scope passes. It does not mean the corresponding end-to-end feature is accepted. Runtime rows explicitly remain NOT VERIFIED or blocked.

| Existing functionality | Local classification | Evidence and remaining runtime scope |
| --- | --- | --- |
| Startup/splash/session/home/navigation/back/deep links | PASS | startup-availability, route-validation, deep-link, load-resource; native restart/back/slow-network remains NOT VERIFIED |
| Register/login/email OTP/recovery/session/logout/profile | PASS | login-network/login-submit/auth-recovery/password-recovery/auth-state-race/profile-save; live OTP/token expiry/account deletion NOT VERIFIED |
| Course/year/categories/listings/search/filters/product details | PASS | search-owner/search-pagination plus retained source-bound course/store tests; live catalog BLOCKED PB03 |
| Checkout/purchase history/restore | BLOCKED BY EXTERNAL DEPENDENCY | Mock routing/history/lifecycle/proof tests PASS; production Play/provider/deployment acceptance open |
| Free/paid Notes/PDF/entitlement/downloads/offline | PASS | notes-entitlement/notes-open/pdf-lifecycle/pdf-remote-retry/final-offline-note/offline-owner; paid Notes ONLINE ONLY; real native/storage NOT VERIFIED |
| Question Papers/course/session/export/web preview | PASS | paper lifecycle/download/session/web-preview and37Deno cases include access denial; device picker/large PDF NOT VERIFIED |
| Free videos/quiz/results/offline submission | PASS | quiz-timer/quiz-input/sync-concurrency plus retained video/quiz tests; server grading/device resume NOT VERIFIED |
| Wallet/referral/reward maturity/expiry/refund/reversal | PASS | Preservation and accepted reduced-baseline financial results; production operational acceptance BLOCKED |
| Notifications/settings/reminders/support/privacy/terms/deletion | NOT VERIFIED | Notification races/routes/disclosures/deletion rate limit PASS; real push/OS settings/support links/deletion retention need acceptance |
| Admin content/users/orders/reporting/configuration | NOT VERIFIED | Types and12 npm entrypoints PASS; permissions/MFA/browser/deployed mutation acceptance missing; financial settings untouched |
| Public website/account links/policies/content links | NOT VERIFIED | Links/account/catalog tests PASS; current deployed pages and browser E2E not exercised |

## Every registered destination

42 stack registrations plus two root gates,47 platform screen files; provider variants select the existing OrderSummary implementation. Zero native destinations were opened in this execution.

| Destination | Runtime classification |
| --- | --- |
| Splash | NOT VERIFIED — automated/retained coverage as above |
| Login | NOT VERIFIED — automated/retained coverage as above |
| Register | NOT VERIFIED — automated/retained coverage as above |
| ForgotPassword | NOT VERIFIED — automated/retained coverage as above |
| ResetPassword | NOT VERIFIED — automated/retained coverage as above |
| Home | NOT VERIFIED — automated/retained coverage as above |
| QuestionPaperYears | NOT VERIFIED — automated/retained coverage as above |
| QuestionPaperSubjects | NOT VERIFIED — automated/retained coverage as above |
| QuestionPaperSessions | NOT VERIFIED — automated/retained coverage as above |
| QuestionPaperPdf | NOT VERIFIED — automated/retained coverage as above |
| SelectCourseYear | NOT VERIFIED — automated/retained coverage as above |
| Years | NOT VERIFIED — automated/retained coverage as above |
| Subjects | NOT VERIFIED — automated/retained coverage as above |
| Chapters | NOT VERIFIED — automated/retained coverage as above |
| ChapterDetails | NOT VERIFIED — automated/retained coverage as above |
| Store | NOT VERIFIED — automated/retained coverage as above |
| Notes | NOT VERIFIED — automated/retained coverage as above |
| Videos | NOT VERIFIED — automated/retained coverage as above |
| QuizTests | NOT VERIFIED — automated/retained coverage as above |
| QuizInfo | NOT VERIFIED — automated/retained coverage as above |
| Quiz | NOT VERIFIED — automated/retained coverage as above |
| Profile | NOT VERIFIED — automated/retained coverage as above |
| EditProfile | NOT VERIFIED — automated/retained coverage as above |
| Referral | NOT VERIFIED — automated/retained coverage as above |
| ReferralTerms | NOT VERIFIED — automated/retained coverage as above |
| ChangePassword | NOT VERIFIED — automated/retained coverage as above |
| MyPurchases | NOT VERIFIED — automated/retained coverage as above |
| Downloads | NOT VERIFIED — automated/retained coverage as above |
| PdfViewer | NOT VERIFIED — automated/retained coverage as above |
| Search | NOT VERIFIED — automated/retained coverage as above |
| Settings | NOT VERIFIED — automated/retained coverage as above |
| StudyReminder | NOT VERIFIED — automated/retained coverage as above |
| Notifications | NOT VERIFIED — automated/retained coverage as above |
| NotificationPreferences | NOT VERIFIED — automated/retained coverage as above |
| PaymentSuccess | NOT VERIFIED — automated/retained coverage as above |
| PaymentFailed | NOT VERIFIED — automated/retained coverage as above |
| OrderSummary | NOT VERIFIED — automated/retained coverage as above |
| PaymentCheckout | NOT VERIFIED — automated/retained coverage as above |
| About | NOT VERIFIED — automated/retained coverage as above |
| Contact | NOT VERIFIED — automated/retained coverage as above |
| Privacy | NOT VERIFIED — automated/retained coverage as above |
| Terms | NOT VERIFIED — automated/retained coverage as above |
| Maintenance | NOT VERIFIED |
| UpdateRequired | NOT VERIFIED |

## Screen implementation inventory

- `mobile-app/src/features/question-papers/screens/QuestionPaperPdfScreen.native.tsx` — NOT VERIFIED on device.
- `mobile-app/src/features/question-papers/screens/QuestionPaperPdfScreen.web.tsx` — NOT VERIFIED on device.
- `mobile-app/src/features/question-papers/screens/QuestionPaperSessionsScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/features/question-papers/screens/QuestionPaperSubjectsScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/features/question-papers/screens/QuestionPaperYearsScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/about/AboutScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/auth/ForgotPasswordScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/auth/LoginScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/auth/RegisterScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/auth/ResetPasswordScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/auth/SplashScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/chapters/ChaptersScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/contact/ContactScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/details/ChapterDetailsScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/downloads/DownloadsScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/home/HomeScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/maintenance/MaintenanceScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/notes/NotesScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/notifications/NotificationPreferencesScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/notifications/NotificationsScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/onboarding/SelectCourseYearScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/payment/OrderSummaryScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/payment/PaymentCheckoutScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/payment/PaymentFailedScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/payment/PaymentSuccessScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/payment/PlayOrderSummaryScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/pdf/PdfViewerScreen.native.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/privacy/PrivacyScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/profile/ChangePasswordScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/profile/EditProfileScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/profile/ProfileScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/purchases/MyPurchasesScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/quiz/QuizInfoScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/quiz/QuizScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/quiz/TestListScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/referral/ReferralScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/referral/ReferralTermsScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/reminder/StudyReminderScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/search/SearchScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/settings/SettingsScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/store/StoreScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/subjects/SubjectsScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/terms/TermsScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/update/UpdateRequiredScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/videos/VideosScreen.tsx` — NOT VERIFIED on device.
- `mobile-app/src/screens/years/YearsScreen.tsx` — NOT VERIFIED on device.

## Admin routes and website pages

| Admin route | Runtime classification |
| --- | --- |
| /login | NOT VERIFIED |
| / | NOT VERIFIED |
| /courses | NOT VERIFIED |
| /years | NOT VERIFIED |
| /subjects | NOT VERIFIED |
| /chapters | NOT VERIFIED |
| /users | NOT VERIFIED |
| /referrals | NOT VERIFIED |
| /review-flags | NOT VERIFIED |
| /question-papers | NOT VERIFIED |
| /notes | NOT VERIFIED |
| /videos | NOT VERIFIED |
| /quiz | NOT VERIFIED |
| /orders | NOT VERIFIED |
| /products | NOT VERIFIED |
| /notifications | NOT VERIFIED |
| /analytics | NOT VERIFIED |
| /settings | NOT VERIFIED |
| * | NOT VERIFIED |

| Website source | Runtime classification |
| --- | --- |
| website/_src/pages/404.html | NOT VERIFIED on deployed website |
| website/_src/pages/about.html | NOT VERIFIED on deployed website |
| website/_src/pages/account-verified.html | NOT VERIFIED on deployed website |
| website/_src/pages/contact.html | NOT VERIFIED on deployed website |
| website/_src/pages/courses.html | NOT VERIFIED on deployed website |
| website/_src/pages/delete-account.html | NOT VERIFIED on deployed website |
| website/_src/pages/disclaimer.html | NOT VERIFIED on deployed website |
| website/_src/pages/download.html | NOT VERIFIED on deployed website |
| website/_src/pages/faq.html | NOT VERIFIED on deployed website |
| website/_src/pages/features.html | NOT VERIFIED on deployed website |
| website/_src/pages/how-it-works.html | NOT VERIFIED on deployed website |
| website/_src/pages/index.html | NOT VERIFIED on deployed website |
| website/_src/pages/note.html | NOT VERIFIED on deployed website |
| website/_src/pages/privacy-policy.html | NOT VERIFIED on deployed website |
| website/_src/pages/question-paper.html | NOT VERIFIED on deployed website |
| website/_src/pages/quiz.html | NOT VERIFIED on deployed website |
| website/_src/pages/refund-policy.html | NOT VERIFIED on deployed website |
| website/_src/pages/reset-password.html | NOT VERIFIED on deployed website |
| website/_src/pages/shipping-policy.html | NOT VERIFIED on deployed website |
| website/_src/pages/terms.html | NOT VERIFIED on deployed website |

## Every local Edge endpoint

All26 entrypoints and the PDF validator worker pass cached Deno checks in evidence/checks/edge-typechecks-cached.log. Hosted behavior is NOT VERIFIED; payment endpoints additionally carry the explicit gates in reports07/09.

| Endpoint entrypoint | Classification |
| --- | --- |
| supabase/functions/attach-external-token/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/create-order/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/create-order-nonplay-test/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/create-order-play-choice/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/create-play-order/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/create-standalone-play-order/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/delete-account/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/get-note-url/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/get-note-url-nonplay-test/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/get-video-url/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/login-with-mobile/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/nonplay-test-catalog/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/play-payment-worker/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/question-paper-access/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/razorpay-compensation-worker/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/razorpay-webhook/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/razorpay-webhook-nonplay-test/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/report-external-transaction/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/request-password-reset-by-mobile/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/send-push-notification/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/sync-play-catalog/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/upload-note-pdf/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/verify-payment/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/verify-payment-nonplay-test/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/verify-play-purchase/index.ts | PASS local typecheck / NOT VERIFIED hosted |
| supabase/functions/verify-standalone-play-purchase/index.ts | PASS local typecheck / NOT VERIFIED hosted |

## API/RPC, migrations and background jobs

[Machine-readable inventory](evidence/feature-inventory.json) lists all104 migration files and literal RPC references extracted from mobile/admin/Edge source. This is a lexical inventory, not an assertion that every historical SQL declaration remains effective. The canonical contract checker verifies eight Edge closures and exact named RPC dependencies; accepted production parity covers171functions only at its retained observation.

| Literal RPC name | Runtime classification |
| --- | --- |
| admin_reject_referral | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| admin_resolve_order_flag | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| admin_set_order_status | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| am_i_admin | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| apply_referral_code | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| attach_ucb_external_token | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| bind_ucb_razorpay_order | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| change_my_phone | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| claim_payment_jobs | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| claim_play_payment_jobs | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| claim_play_price_sync | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| claim_play_recovery_cursor | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| claim_play_void_sweep | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| claim_razorpay_compensation | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| claim_ucb_external_refund | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| create_play_order | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| create_priced_order | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| enqueue_payment_jobs | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| enqueue_play_payment_jobs | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| erase_user_data | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| finish_note_pdf_validation | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| finish_payment_job | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| finish_play_payment_job | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| finish_play_recovery_cursor | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| finish_razorpay_compensation | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_admin_analytics | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_admin_quiz_tests | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_maintenance_mode | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_my_play_fulfillment | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_my_purchase_destinations | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_my_purchase_history | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_my_referral_list | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_my_referrals | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_my_verified_quiz_stats | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_my_wallet | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| get_public_quiz_tests | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| handle_payment_dispute | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| handle_payment_refund | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| is_admin_account | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| mark_ucb_report_attempt | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| play_duplicate_recorded | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| play_entitlement_committed | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| prepare_notes_choice_checkout | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| prepare_razorpay_compensation | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| products_update | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| question_papers_delete | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| question_papers_update | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| queue_capture_compensation | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| quote_my_order | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| rate_limit_hit | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| razorpay_entitlement_committed | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| record_notes_choice_authorization | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| record_payment_capture | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| record_play_void_tokens | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| record_provider_event | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| register_push_token | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| reserve_note_pdf_validation | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| reserve_notification_request | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| reverse_play_payment | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| reverse_refunded_capture | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| save_note_with_upload | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| set_my_course_year | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| settle_play_purchase | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| settle_razorpay_payment | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| submit_quiz_attempt | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| user_can_access_note_with_aal | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |
| user_can_access_video_with_aal | NOT VERIFIED hosted; selected contracts covered by manifests/local tests |

Existing job families: Play catalog/consume/reconcile/voids, Razorpay compensation, Wallet maturity/expiry, push delivery and retention schedules. Definitions are retained in Supabase cron/operations SQL and prior Edge inventory; deployment identity, active state, secret agreement, deadlines and real delivery are NOT VERIFIED. No worker or schedule was activated. [Migration dispositions](09-BACKEND-DEPLOYMENT-READINESS.md).
