import { useSafeAreaInsets } from 'react-native-safe-area-context';
import React, { useCallback, useEffect, useRef, useState } from "react";
import { ScrollView, View, Text, StyleSheet, TouchableOpacity, AppState } from "react-native";

import { useRoute, useNavigation, useFocusEffect, CommonActions } from "@react-navigation/native";

import { COLORS } from "../../theme/colors";
import { FONT } from "../../theme/fonts";
import { SPACING } from "../../theme/spacing";
import { RADIUS } from "../../theme/radius";
import { SHADOW } from "../../theme/shadows";
import { getCurrentUser } from "../../services/authState";
import { recoverPayment } from "../../services/paymentService";

// Shared recovery route. Current Razorpay checkout supplies explicit state hints;
// historical Play routes use My Purchases and its build-gated restoration flow.
// Navigation parameters select presentation only, never payment/access authority.
//
// PENDING/CONFIRMING MODE: when PaymentCheckoutScreen couldn't get a
// definite verdict in time (verify-payment call dropped, e.g. from the
// WebView being backgrounded for a UPI app switch, and the ~24s recovery
// window ran out before Razorpay's autocapture actually finished), it
// routes here with `pending: true` instead of a hard failure - the
// payment genuinely might still be going through, so this screen keeps
// checking in the background (on an interval, and every time the app
// comes back to the foreground) and auto-redirects to PaymentSuccess the
// instant verify-payment's recovery path confirms it. This is what stops
// "payment actually succeeded, webhook granted it, but the app still
// shows a failure" - the old code gave up after 24s with no way to ever
// find out it was wrong.
const POLL_INTERVAL_MS = 8000;
const MAX_POLL_MINUTES = 10;

export type PaymentFailureState = "cancelled" | "pending" | "verification_timeout" |
  "network_interruption" | "provider_failure" | "uncertain" | "completed" |
  "recoverable" | "support_required";

// Navigation hints select copy only. They never establish payment or access.
export function describePaymentState(input: { state?: PaymentFailureState; pending?: boolean; authRequired?: boolean }) {
  const state = input.pending ? (input.state === "network_interruption" ? "network_interruption" :
    input.state === "verification_timeout" ? "verification_timeout" : "pending") : input.state ?? "uncertain";
  const copy: Record<PaymentFailureState, { title: string; message: string }> = {
    cancelled: { title: "Checkout cancelled", message: "Checkout was closed. If you approved a payment or money was deducted, check My Purchases before starting another checkout." },
    pending: { title: "Confirming Your Payment", message: "Your payment is still being confirmed. Notes unlock only after the server confirms your purchase and access." },
    verification_timeout: { title: "Payment confirmation delayed", message: "The verification wait ended before payment could be confirmed. Payment may still complete." },
    network_interruption: { title: "Payment status unavailable", message: "The connection was interrupted. Payment may have completed even though its confirmation did not reach this app." },
    provider_failure: { title: "Payment provider reported a problem", message: "The provider could not complete this checkout attempt. Check My Purchases and contact support if money was deducted." },
    uncertain: { title: "Payment status needs checking", message: "We cannot confirm the payment outcome yet. Check your existing purchase before making another payment." },
    completed: { title: "Check your completed purchase", message: "This purchase was reported as completed or already owned. Open My Purchases to confirm access. Contact support about any extra charge." },
    recoverable: { title: "Recover your purchase", message: "Your existing purchase needs another status check. Use My Purchases to recover access without starting a new payment." },
    support_required: { title: "Payment update", message: "This payment has not confirmed Notes access. Contact support with the order ID to review the payment or refund before paying again." },
  };
  const selected = Object.prototype.hasOwnProperty.call(copy, state) ? copy[state] : copy.uncertain;
  return { ...selected, title: input.authRequired ? "Sign in to Check Payment" : selected.title };
}

export default function PaymentFailedScreen() {
  const insets = useSafeAreaInsets();
  const route = useRoute<any>();
  const navigation = useNavigation<any>();

  const { title, reason, pending, verifyUrl, internalOrderId, paymentId, provider, authRequired, state } = route.params ?? {};

  const recoveryOwner = useRef(getCurrentUser()?.id);
  const authPaused = useRef(!!authRequired);
  const [authMessage, setAuthMessage] = useState<string | null>(authRequired ? reason || "Sign in to the account used for this payment, then check My Purchases. Do not pay again." : null);
  const [terminalReason, setTerminalReason] = useState<string | null>(null);
  const resolvedRef = useRef(false);
  const pollCountRef = useRef(0);
  const focused = useRef(false);
  const focusGeneration = useRef(0);
  const checking = useRef(false);
  const statusReason = terminalReason ?? reason;

  function goTo(screenName: string) {
    navigation.dispatch(
      CommonActions.reset({
        index: 1,
        routes: [{ name: "Home" }, { name: screenName }],
      })
    );
  }

  const checkStatus = useCallback(async () => {
    if (authPaused.current || !focused.current || checking.current || resolvedRef.current || !pending || !internalOrderId ||
        (provider === "play" || !verifyUrl)) return;
    // Give up quietly after MAX_POLL_MINUTES - the student can still see
    // it unlock on its own via My Purchases, or reach out to support with
    // the Payment ID shown below.
    if (pollCountRef.current * (POLL_INTERVAL_MS / 1000) > MAX_POLL_MINUTES * 60) return;
    pollCountRef.current += 1;
    checking.current = true;
    const run = focusGeneration.current;
    try {
      if (getCurrentUser()?.id !== recoveryOwner.current) {
        authPaused.current = true;
        setAuthMessage("Sign in to the account used for this payment, then check My Purchases. Do not pay again.");
        return;
      }
      const result = await recoverPayment(verifyUrl, internalOrderId, recoveryOwner.current);
      if (!focused.current || resolvedRef.current || run !== focusGeneration.current) return;
      if (("authRequired" in result && result.authRequired) || getCurrentUser()?.id !== recoveryOwner.current) {
        authPaused.current = true;
        setAuthMessage(result.message || "Sign in to the account used for this payment, then check My Purchases. Do not pay again.");
        return;
      }
      if (!result.success && result.pending === false) {
        resolvedRef.current = true;
        setTerminalReason(result.message || "This payment could not unlock the Notes. Contact support before paying again.");
        return;
      }
      if (result.success) {
        resolvedRef.current = true;
        navigation.dispatch(
          CommonActions.reset({
            index: 1,
            routes: [
              { name: "Home" },
              {
                name: "PaymentSuccess",
                params: { title, amount: result.amount, orderId: internalOrderId },
              },
            ],
          })
        );
      }
    } catch {
      // Transient - the next interval tick or app-resume will try again.
    } finally { checking.current = false; }
  }, [pending, verifyUrl, internalOrderId, title, navigation, provider]);

  // Poll on an interval while this screen is focused.
  useFocusEffect(
    useCallback(() => {
      focused.current = true;
      if (!pending || provider === "play") return () => { focused.current = false; };
      void checkStatus();
      const interval = setInterval(checkStatus, POLL_INTERVAL_MS);
      return () => { focused.current = false; focusGeneration.current++; clearInterval(interval); };
    }, [pending, provider, checkStatus])
  );

  // Also re-check immediately whenever the app comes back to the
  // foreground (e.g. student switched away and back), rather than waiting
  // for the next interval tick.
  useEffect(() => {
    if (!pending || provider === "play") return;
    const sub = AppState.addEventListener("change", (state) => {
      if (state === "active") checkStatus();
    });
    return () => sub.remove();
  }, [pending, provider, checkStatus]);

  const presentation = describePaymentState({ state: terminalReason ? "support_required" : state,
    pending: !!pending && !terminalReason, authRequired: !!authMessage });
  const play = provider === "play";
  return (
    <ScrollView style={styles.screen} contentContainerStyle={[styles.container, {paddingTop: insets.top + SPACING.xl, paddingBottom: insets.bottom + SPACING.xl}]}>
      <Text accessibilityRole="header" style={styles.title}>{presentation.title}</Text>
      <Text style={styles.subtitle}>{presentation.message}</Text>
      {play && <Text style={styles.subtitle}>
        For a supported Google Play build, use Restore Purchases in My Purchases with the original Google Play and MedVeda accounts. For an earlier order or unavailable restore, contact support. Do not pay again.
      </Text>}
      <View style={styles.reasonCard}>
        <Text style={styles.reasonLabel}>Details</Text>
        <Text style={styles.reasonText}>
          {title || "Your purchase"}
          {authMessage ? `. ${authMessage}` : !play && statusReason ? `. ${statusReason}` : ""}
          {internalOrderId ? ` Order ID: ${internalOrderId}` : ""}
          {paymentId ? ` Payment ID: ${paymentId}` : ""}
        </Text>
      </View>
      <Text style={styles.note}>
        No need to pay again while the outcome is uncertain. Check My Purchases. If access is still unavailable after {MAX_POLL_MINUTES} minutes, contact support with the order or payment ID.
      </Text>
      <TouchableOpacity accessibilityRole="button" style={styles.primaryButton} onPress={() => {
        resolvedRef.current = true;
        goTo("MyPurchases");
      }}>
        <Text style={styles.primaryButtonText}>Check My Purchases</Text>
      </TouchableOpacity>
      <TouchableOpacity accessibilityRole="button" style={styles.secondaryButton} onPress={() => {
        resolvedRef.current = true;
        goTo("Contact");
      }}>
        <Text style={styles.secondaryButtonText}>Contact Support</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  screen: {flex:1, backgroundColor:COLORS.background},
  container: {
    flexGrow: 1,
    backgroundColor: COLORS.background,
    alignItems: "center",
    justifyContent: "center",
    padding: SPACING.xl,
  },

  iconCircle: {
    width: 96,
    height: 96,
    borderRadius: 48,
    backgroundColor: `${COLORS.error}1F`,
    alignItems: "center",
    justifyContent: "center",
    marginBottom: SPACING.lg,
  },

  icon: {
    fontSize: 52,
  },

  title: {
    fontSize: FONT.heading,
    fontWeight: "800",
    color: COLORS.text,
    textAlign: "center",
  },

  subtitle: {
    fontSize: FONT.body,
    color: COLORS.subtitle,
    textAlign: "center",
    marginTop: SPACING.sm,
  },

  reasonCard: {
    width: "100%",
    backgroundColor: COLORS.card,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: RADIUS.lg,
    padding: SPACING.lg,
    marginTop: SPACING.lg,
    ...SHADOW.card,
  },

  reasonLabel: {
    fontSize: FONT.small,
    color: COLORS.subtitle,
    marginBottom: 4,
  },

  reasonText: {
    fontSize: FONT.small,
    color: COLORS.text,
    fontWeight: "600",
  },

  note: {
    fontSize: FONT.tiny,
    color: COLORS.subtitle,
    textAlign: "center",
    marginTop: SPACING.lg,
    marginBottom: SPACING.xl,
    lineHeight: 18,
  },

  primaryButton: {
    width: "100%",
    backgroundColor: COLORS.accent,
    padding: 16,
    borderRadius: RADIUS.md,
    alignItems: "center",
    marginBottom: SPACING.md,
  },

  primaryButtonText: {
    color: COLORS.background,
    textAlign: "center",
    fontSize: FONT.body,
    fontWeight: "700",
  },

  secondaryButton: {
    width: "100%",
    backgroundColor: COLORS.card,
    borderWidth: 1,
    borderColor: COLORS.border,
    padding: 16,
    borderRadius: RADIUS.md,
    alignItems: "center",
  },

  secondaryButtonText: {
    color: COLORS.text,
    fontSize: FONT.body,
    fontWeight: "700",
  },
});
