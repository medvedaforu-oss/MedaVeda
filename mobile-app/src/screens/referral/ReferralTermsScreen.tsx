import React, { useCallback, useEffect, useState } from "react";
import { ScrollView, Text, StyleSheet, ActivityIndicator, Linking, View, TouchableOpacity } from "react-native";
import { paymentProvider } from "../../config/paymentProvider";

import { fetchReferralSettings, formatRupees, walletProductsText, ReferralSettings } from "../../services/referralsService";

import { COLORS } from "../../theme/colors";
import { FONT } from "../../theme/fonts";
import { SPACING } from "../../theme/spacing";

// Provider limitations are always shown locally. Additional hosted terms never replace them.
// Every number below is read from referral_settings (fetched fresh each time this
// screen opens). Values may change before settlement; eligibility remains server-authoritative.
export default function ReferralTermsScreen() {
  const [s, setS] = useState<ReferralSettings | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    await fetchReferralSettings()
      .then(async (settings) => {
        if (!settings) throw new Error("Terms unavailable");
        setS(settings);
      })
      .catch(() => setError("Referral terms are unavailable. Please try again."))
      .finally(() => setLoading(false));
  }, []);
  useEffect(() => { void load(); }, [load]);

  if (!loading && (error || !s)) return (
    <View style={styles.container}>
      <Text accessibilityRole="alert" style={styles.body}>{error || "Referral terms are unavailable."}</Text>
      <TouchableOpacity accessibilityRole="button" accessibilityLabel="Retry referral terms" onPress={load}>
        <Text style={styles.body}>Retry</Text>
      </TouchableOpacity>
    </View>
  );
  if (loading || !s) {
    return (
      <View style={[styles.container, { justifyContent: "center" }]}>
        <ActivityIndicator color={COLORS.accent} />
      </View>
    );
  }

  const cap = s.friendDiscountMax != null ? `, up to ${formatRupees(s.friendDiscountMax)},` : "";
  const items = [
    `Enter a referral code at signup. Interrupted attribution can resume for the same account within the configured ${s.applyWindowDays}-day signup window, before the first purchase. One code per account; self-referral is not allowed.`,
    !s.enabled ? `The referral program is currently disabled; no new referral checkout benefits apply.`
      : paymentProvider === "razorpay"
      ? `An eligible friend gets ${s.friendDiscountPercent}% off${cap} on their first Razorpay checkout. The discount is calculated on the selling price shown in the app. Google Play purchases have no referral checkout discount.`
      : paymentProvider === "play" ? `Google Play charges the listed price. No referral checkout discount applies to Google Play purchases.`
      : `Purchases and referral checkout benefits are currently unavailable in this app.`,
    s.enabled && paymentProvider !== "disabled"
      ? `An eligible first production purchase may earn the referrer ${formatRupees(s.referrerCreditAmount)} of referral balance under the current settings, including eligible Google Play purchases. One reward per friend; test purchases do not qualify.`
      : `New referral rewards and checkout benefits are currently unavailable. Existing balances retain their earned terms.`,
    `New rewards are held for ${s.creditHoldDays} days; a review or a dispute may delay availability. If your friend's payment is refunded during the hold, the reward is cancelled. A refund after release may recover the reward from your available balance.`,
    paymentProvider === "razorpay" && s.enabled
      ? `Referral balance can be used on ${walletProductsText(s.walletProductTypes)} purchases through Razorpay, up to ${s.walletMaxPercent}% of the price after any referral discount. Google Play purchases do not support Wallet redemption.`
      : `Wallet redemption is not available ${paymentProvider === "play" ? "on Google Play purchases" : "in this app right now"}.`,
    `Referral balance has no cash value and cannot be withdrawn or transferred.${s.creditExpiryDays ? ` New rewards expire ${s.creditExpiryDays} days after they actually become available.` : ""}`,
    `Accounts found abusing the program (fake accounts, self-referrals) may lose rewards or be suspended. MedVeda may change or end the program at any time. Expiry changes apply to newly earned credits. Existing credits keep their dates.`,
  ];

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ paddingBottom: SPACING.xl }}>
      <Text style={styles.title}>Referral terms</Text>
      {!s.enabled && <Text style={styles.body}>The referral program is currently disabled. The configured offer below does not grant new benefits while disabled.</Text>}
      {items.map((t, i) => (
        <Text key={i} style={styles.body}>
          {i + 1}. {t}
        </Text>
      ))}
      {s.termsUrl && paymentProvider === "razorpay" && (
        <TouchableOpacity accessibilityRole="link" onPress={() => { void Linking.openURL(s.termsUrl!).catch(() => setError("Additional terms could not be opened. Please try again.")); }}>
          <Text style={styles.body}>Additional referral terms</Text>
        </TouchableOpacity>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: COLORS.background, padding: SPACING.lg, paddingTop: 60 },
  title: { fontSize: FONT.title, fontWeight: "bold", color: COLORS.text, marginBottom: SPACING.md },
  body: { color: COLORS.subtitle, fontSize: FONT.body, marginBottom: SPACING.md, lineHeight: 22 },
});
