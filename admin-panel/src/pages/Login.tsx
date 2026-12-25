import { useEffect, useRef, useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";

import { supabase } from "../config/supabase";

type Step = "password" | "setup" | "challenge" | "enroll";

export default function Login() {
  const navigate = useNavigate();
  const location = useLocation() as { state?: { from?: string } };

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // Server-side am_i_admin() remains authoritative throughout the staged rollout.
  const [step, setStep] = useState<Step>("password");
  const [factorId, setFactorId] = useState("");
  const [choices, setChoices] = useState<{ id: string; friendly_name?: string }[]>([]);
  const [qr, setQr] = useState("");
  const [secret, setSecret] = useState("");
  const [code, setCode] = useState("");
  const [canSkipEnroll, setCanSkipEnroll] = useState(false);

  const owner = useRef<string | null>(null);
  const generation = useRef(0);
  const busy = useRef(false);

  function invalidateRequests() {
    generation.current++;
    busy.current = false;
  }

  function reset(message: string) {
    invalidateRequests();
    owner.current = null;
    setLoading(false);
    setStep("password");
    setError(message);
    setCode("");
    setPassword("");
    setFactorId("");
    setChoices([]);
    setQr("");
    setSecret("");
    setCanSkipEnroll(false);
  }

  async function finish(run: number, requireVerified = true) {
    const { data: aal, error } = await supabase.auth.mfa.getAuthenticatorAssuranceLevel();
    if (error) throw error;
    if (requireVerified ? aal.currentLevel !== "aal2" : aal.nextLevel === "aal2") {
      throw new Error("Assurance changed");
    }
    const { data: allowed, error: denied } = await supabase.rpc("am_i_admin");
    if (denied) throw denied;
    if (generation.current !== run) return;
    if (allowed !== true) {
      setCanSkipEnroll(false);
      setError("Access could not be confirmed. Sign out and sign in again or contact the project owner.");
      return;
    }
    setQr("");
    setSecret("");
    setCode("");
    navigate(location.state?.from || "/", { replace: true });
  }

  async function reject(message: string) {
    const { error: signOutError } = await supabase.auth.signOut({ scope: "local" });
    if (signOutError) throw signOutError;
    reset(message);
  }

  async function perform(task: (run: number) => Promise<void>) {
    if (busy.current) return;
    busy.current = true;
    const run = ++generation.current;
    setLoading(true);
    setError("");
    try {
      await task(run);
    } catch (reason) {
      if (run !== generation.current) return;
      const { code: cause, message, status } = (reason ?? {}) as { code?: string; message?: string; status?: number };
      if (cause === "mfa_challenge_expired") {
        setError("That challenge expired. Enter a fresh code from your authenticator app.");
      } else if (cause === "mfa_verification_failed" || cause === "mfa_factor_not_found") {
        setError("That code didn't work. Check the authenticator and try a fresh code.");
      } else if (cause === "invalid_credentials" || message?.includes("Invalid login credentials")) {
        setError("Incorrect email or password.");
      } else if (status === 429 || message?.includes("rate limit")) {
        setError("Too many attempts. Please try again later.");
      } else if (status === 401 || ["bad_jwt", "session_expired", "session_not_found", "PGRST301", "PGRST303"].includes(cause ?? "")) {
        reset("Your session expired. Please sign in again.");
      } else {
        setError("Could not complete this step. Try again or contact the project owner.");
      }
      setCode("");
    } finally {
      if (run === generation.current) {
        busy.current = false;
        setLoading(false);
      }
    }
  }

  // Decide what a signed-in session still needs before the panel opens.
  async function continueAfterPassword(run: number, userId: string) {
    if (generation.current !== run) return;
    owner.current = userId;
    const { data: isAccount, error: acctError } = await supabase.rpc("is_admin_account");
    if (generation.current !== run) return;
    if (acctError) throw acctError;
    if (!isAccount) return reject("This account doesn't have admin access.");

    const { data: aal, error: aalError } = await supabase.auth.mfa.getAuthenticatorAssuranceLevel();
    if (aalError) throw aalError;

    if (generation.current !== run) return;
    if (aal.currentLevel === "aal2") return finish(run);

    if (aal.nextLevel === "aal2") {
      const { data: factors, error: listError } = await supabase.auth.mfa.listFactors();
      if (listError) throw listError;
      if (generation.current !== run) return;
      const totp = factors.totp[0];
      if (!totp) throw new Error("No verified authenticator found.");
      setChoices(factors.totp);
      setFactorId(totp.id);
      setCode("");
      setStep("challenge");
      return;
    }

    // No verified factor yet. While the server does not require MFA the admin may skip once.
    const { data: allowed, error } = await supabase.rpc("am_i_admin");
    if (error) throw error;
    if (generation.current !== run) return;
    setCanSkipEnroll(allowed === true);
    setStep("setup");
  }

  async function startEnroll(run: number) {
    // Only an explicit action starts enrollment. Leave all existing factors intact.
    const session = await supabase.auth.getSession();
    if (session.error) throw session.error;
    if (generation.current !== run) return;
    if (session.data.session?.user.id !== owner.current) return reset("Please sign in again.");
    const { data, error: enrollError } = await supabase.auth.mfa.enroll({
      factorType: "totp",
      friendlyName: "MedVeda Admin " + Date.now(),
    });
    if (enrollError) throw enrollError;
    if (generation.current !== run) return;
    setFactorId(data.id);
    setQr(data.totp.qr_code);
    setSecret(data.totp.secret);
    setCode("");
    setStep("enroll");
  }

  async function handleCode(e: React.FormEvent) {
    e.preventDefault();
    if (step === "setup") return perform(startEnroll);
    if (!factorId || code.length !== 6) return;
    await perform(async run => {
      const { error: verifyError } = await supabase.auth.mfa.challengeAndVerify({
        factorId,
        code: code.trim(),
      });
      if (verifyError) throw verifyError;
      if (generation.current === run) await finish(run);
    });
  }

  // A page refresh (or being bounced here at AAL1) resumes the MFA step instead of asking for the password again.
  useEffect(() => {
    const { data: listener } = supabase.auth.onAuthStateChange((event, session) => {
      if (event === "SIGNED_OUT" || (owner.current && session?.user.id !== owner.current)) {
        reset("Your session changed. Please sign in again.");
      }
    });
    void perform(async run => {
      const { data, error: sessionError } = await supabase.auth.getSession();
      if (sessionError) throw sessionError;
      if (data.session) await continueAfterPassword(run, data.session.user.id);
    });
    return () => {
      invalidateRequests();
      listener.subscription.unsubscribe();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    await perform(async run => {
      const { data, error: signInError } = await supabase.auth.signInWithPassword({
        email: email.trim(),
        password,
      });
      if (signInError) throw signInError;
      setPassword("");
      await continueAfterPassword(run, data.user.id);
    });
  }

  if (step !== "password") {
    return (
      <div className="min-h-screen bg-slate-100 flex items-center justify-center p-4">
        <form onSubmit={handleCode} className="bg-white rounded-xl border border-gray-200 p-6 w-full max-w-sm">
          <h1 className="text-2xl font-bold mb-1">🌿 MedVeda Admin</h1>
          <p className="text-sm leading-6 text-gray-500 mb-5">
            {step === "challenge"
              ? "Enter the 6-digit code from your authenticator app."
              : step === "setup" ? "Set up two-step verification with an authenticator app to protect your admin account."
              : "Scan the QR code with your authenticator app, then enter the code it shows."}
          </p>
          {error && <div role="alert" className="bg-red-50 text-red-700 text-sm rounded-lg p-3 mb-4">{error}</div>}
          {step === "enroll" && (
            <div className="mb-4 text-center">
              <img src={qr} alt="Authenticator QR code" className="mx-auto w-44 h-44" />
              <p className="text-xs text-gray-500 mt-2 break-all">
                Can't scan? Enter this key manually: <span className="font-mono">{secret}</span>
              </p>
            </div>
          )}
          {step === "challenge" && choices.length > 1 && (
            <select aria-label="Authenticator" value={factorId} disabled={loading}
              onChange={e => { setFactorId(e.target.value); setCode(""); }}
              className="w-full min-h-11 mb-3 border rounded-lg">
              {choices.map((choice, index) => <option key={choice.id} value={choice.id}>{choice.friendly_name || "Authenticator " + (index + 1)}</option>)}
            </select>
          )}
          {step !== "setup" && <input aria-label="Authenticator code"
            inputMode="numeric"
            pattern="[0-9]{6}"
            maxLength={6}
            required
            autoComplete="one-time-code"
            placeholder="123456"
            value={code}
            onChange={(e) => setCode(e.target.value.replace(/\D/g, ""))}
            className="w-full min-h-11 border border-gray-300 rounded-lg px-3 py-2 text-sm mb-4 tracking-widest text-center focus:outline-none focus:ring-2 focus:ring-green-600"
          />}
          <button
            type="submit"
            disabled={loading || (step !== "setup" && code.length !== 6)}
            className="w-full min-h-11 bg-green-700 hover:bg-green-800 disabled:opacity-60 text-white text-sm font-semibold rounded-lg py-2.5 transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-green-700"
          >
            {loading ? "Please wait..." : step === "setup" ? "Set up authenticator" : step === "enroll" ? "Verify and finish setup" : "Verify"}
          </button>
          {step === "setup" && canSkipEnroll && (
            <button type="button" disabled={loading} onClick={() => perform(run => finish(run, false))} className="w-full min-h-11 mt-2 text-sm text-gray-600 underline focus-visible:outline-2 focus-visible:outline-green-700">
              Skip for now (only until MFA is switched on)
            </button>
          )}
          <p className="mt-3 text-sm text-gray-600">Lost access? Use another verified authenticator or contact the project owner for identity checks. Never share a code or setup key.</p>
          <button type="button" disabled={loading} onClick={() => perform(() => reject(""))} className="w-full min-h-11 mt-2 text-sm text-gray-600 underline focus-visible:outline-2 focus-visible:outline-green-700">
            Sign out
          </button>
        </form>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-100 flex items-center justify-center p-4">
      <form
        onSubmit={handleSubmit}
        className="bg-white rounded-xl border border-gray-200 p-6 w-full max-w-sm"
      >
        <h1 className="text-2xl font-bold mb-1">🌿 MedVeda Admin</h1>
        <p className="text-sm leading-6 text-gray-500 mb-5">Sign in to manage content</p>

        {error && (
          <div role="alert" className="bg-red-50 text-red-700 text-sm rounded-lg p-3 mb-4">
            {error}
          </div>
        )}

        <label className="block text-sm font-medium text-gray-700 mb-1" htmlFor="admin-email">
          Email
        </label>
        <input id="admin-email" aria-label="Email"
          type="email"
          required
          autoComplete="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full min-h-11 border border-gray-300 rounded-lg px-3 py-2 text-sm mb-4 focus:outline-none focus:ring-2 focus:ring-green-600"
        />

        <label htmlFor="admin-password" className="block text-sm font-medium text-gray-700 mb-1">
          Password
        </label>
        <input id="admin-password" aria-label="Password"
          type="password"
          required
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="w-full min-h-11 border border-gray-300 rounded-lg px-3 py-2 text-sm mb-6 focus:outline-none focus:ring-2 focus:ring-green-600"
        />

        <button
          type="submit"
          disabled={loading}
          className="w-full min-h-11 bg-green-700 hover:bg-green-800 disabled:opacity-60 text-white text-sm font-semibold rounded-lg py-2.5 transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-green-700"
        >
          {loading ? "Signing in..." : "Sign In"}
        </button>
      </form>
    </div>
  );
}
