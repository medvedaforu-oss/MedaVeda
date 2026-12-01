import { useSafeAreaInsets } from 'react-native-safe-area-context';
import usePurchaseResource from "../../hooks/usePurchaseResource";
import { getAuthEpoch, getCurrentUser } from "../../services/authState";
import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  ActivityIndicator,
  RefreshControl,
} from "react-native";

import { useFocusEffect, useNavigation } from "@react-navigation/native";

import EmptyState from "../../components/EmptyState";
import ErrorState from "../../components/ErrorState";
import BottomNav from "../../components/BottomNav";
import CustomButton from "../../components/CustomButton";

import { fetchPurchaseDestinations, PurchaseDestination } from "../../services/purchaseNavigation";
import { fetchMyPurchases } from "../../services/purchasesService";
import { ProductScope } from "../../services/productsService";
import { paymentProvider } from "../../config/paymentProvider";
import { recoverMyPendingPayments } from "../../services/paymentService";

import { COLORS } from "../../theme/colors";
import { FONT } from "../../theme/fonts";
import { SPACING } from "../../theme/spacing";
import { RADIUS } from "../../theme/radius";
import { SHADOW } from "../../theme/shadows";

// SRS Part 4, section 4 - Orders & Purchase History:
// Order ID, Package Name, Amount, Payment Date, Payment Status.
// (Download Invoice is explicitly listed there as a future item.)

const SCOPE_LABEL: Record<ProductScope, string> = {
  chapter: "Chapter Pack",
  subject: "Subject Pack",
  year: "Year Pack",
  bundle: "Lifetime / Multi-Year Bundle",
};

const STATUS_STYLE: Record<string, { label: string; color: string }> = {
  success: { label: "✅ Paid", color: COLORS.success },
  paid: { label: "✅ Paid", color: COLORS.success },
  completed: { label: "✅ Paid", color: COLORS.success },
  pending: { label: "⏳ Pending", color: COLORS.warning },
  failed: { label: "❌ Failed", color: COLORS.error },
  created: { label: "⏳ Awaiting payment", color: COLORS.warning },
  cancelled: { label: "Cancelled", color: COLORS.subtitle },
  refunded: { label: "Refunded", color: COLORS.subtitle },
  duplicate: { label: "Payment review required", color: COLORS.warning },
  chargeback: { label: "Reversed", color: COLORS.error },
};

function statusFor(status?: string) {
  if (!status) return { label: "Status unavailable", color: COLORS.subtitle };
  return STATUS_STYLE[status.toLowerCase()] ?? { label: "Status unavailable", color: COLORS.subtitle };
}

function formatDate(ms?: number) {
  if (ms === undefined || !Number.isFinite(ms)) return "—";
  return new Date(ms).toLocaleDateString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

export default function MyPurchasesScreen() {
  const insets = useSafeAreaInsets();
  const navigation = useNavigation<any>();
  const { value: purchases, loading, error, refresh: load } = usePurchaseResource(fetchMyPurchases);
  const [restoreRun, setRestoreRun] = useState(0);
  const [restore, setRestore] = useState({ message: "", retry: false, running: false });

  const opening = useRef(false), mounted = useRef(true), openRun = useRef({generation:0});
  const [openingId, setOpeningId] = useState<string | null>(null);
  const [accessError, setAccessError] = useState('');
  const [choices, setChoices] = useState<{id: string; destinations: PurchaseDestination[]} | null>(null);
  useEffect(() => { const run = openRun.current; mounted.current=true; return () => { mounted.current=false; run.generation++; }; }, []);
  useFocusEffect(useCallback(() => { setAccessError(''); setChoices(null); return () => { openRun.current.generation++; }; }, []));
  async function openContent(id: string, yearId?: string) {
    if (opening.current) return;
    const owner = getCurrentUser()?.id, epoch = getAuthEpoch(), run = ++openRun.current.generation;
    const current = () => mounted.current && run === openRun.current.generation && getCurrentUser()?.id === owner && getAuthEpoch() === epoch && navigation.isFocused();
    opening.current=true; setOpeningId(id); setAccessError('');
    try {
      const destinations = await fetchPurchaseDestinations(id);
      if (!current()) return;
      const selected = yearId ? destinations.find(d => d.params.yearId === yearId) : destinations.length === 1 ? destinations[0] : undefined;
      if (selected) navigation.navigate(selected.route, selected.params);
      else if (yearId) setAccessError('This year is unavailable. Restore or contact support.');
      else setChoices({id, destinations});
    } catch (error) { if (current()) setAccessError(error instanceof Error ? error.message : 'Content unavailable. Restore or contact support.'); }
    finally { opening.current=false; if(mounted.current) setOpeningId(null); }
  }

  // Refresh every time the screen is focused, so a purchase made just now
  // (via the external Razorpay checkout page) shows up on return.
  useFocusEffect(
    useCallback(() => {
      let active = true;
      const owner = getCurrentUser()?.id;
      const epoch = getAuthEpoch();
      const current = () => active && getCurrentUser()?.id === owner && getAuthEpoch() === epoch;
      load();
      if (paymentProvider === "play" || paymentProvider === "razorpay") setRestore({
        message: paymentProvider === "play" ? (restoreRun > 0 ? "Retrying Google Play recovery…" : "Checking Google Play purchases…") : "Checking recent payment recovery…", retry: false, running: true,
      });
      // History renders immediately; bounded recovery refreshes it if a recent
      // provider-captured attempt was lost when the app process ended.
      const recovery = paymentProvider === "play"
        ? import("../../services/playBillingService").then(service => service.restorePlayPurchases()).then(summary => {
          if (current()) {
            const retry = summary.pending > 0 || summary.failed > 0 || summary.recoverableErrors > 0;
            const message = summary.recoverableErrors > 0
              ? "Google Play recovery is unavailable. Retry or contact MedVeda support; do not pay again."
              : summary.pending > 0 ? "A purchase is awaiting confirmation. Retry restore or contact MedVeda support; do not pay again."
              : summary.failed > 0 ? "A purchase needs review. Contact MedVeda support before paying again."
              : summary.confirmed > 0 ? "Purchase verified. Your history has been refreshed."
              : "No Google Play purchases waiting for restore.";
            setRestore({ message, retry, running: false });
          }
          return true; // Pending/failed status can change even without a grant.
        })
        : recoverMyPendingPayments();
      void recovery.then((recovered) => {
        if (!current()) return;
        if (paymentProvider === "razorpay") {
          setRestore({message: recovered ? "Purchase confirmed. Your history has been refreshed." : "No additional purchase was confirmed. Refresh your history; unresolved or older transactions may need support. Do not pay again.", retry: true, running: false});
          void load();
        } else if (recovered) load();
      }).catch(() => {
        if (current() && (paymentProvider === "play" || paymentProvider === "razorpay")) setRestore({
          message: paymentProvider === "play" ? "Google Play recovery is unavailable. Retry or contact MedVeda support; do not pay again." : "Purchase recovery is unavailable. Retry or contact MedVeda support; do not pay again.", retry: true, running: false,
        });
      });
      return () => { active = false; };
    }, [load, restoreRun])
  );

  const header = <View>        <Text style={styles.title}>My Purchases</Text>
        <Text style={styles.subtitle}>Your order & payment history</Text>
        {!!restore.message && <Text accessibilityLiveRegion="polite" style={styles.subtitle}>{restore.message}</Text>}
        {paymentProvider === "play" && <CustomButton title={restore.retry ? "Retry Play restore" : "Restore Google Play purchases"} disabled={restore.running}
          onPress={() => setRestoreRun(value => value + 1)} />}
        {paymentProvider === "razorpay" && <CustomButton title="Check recent payment status" disabled={restore.running} onPress={() => setRestoreRun(value => value + 1)} />}
        <Text style={styles.subtitle}>Pending or charged without access? Restore and refresh. Contact support with your order ID before paying again.</Text>
        <CustomButton title="Contact support" onPress={() => navigation.navigate("Contact")} />
        {!!accessError && <ErrorState message={accessError} onRetry={() => { setAccessError(''); void load(); }} />}

</View>;

  return (
    <View style={styles.screen}>
      <View style={[styles.container, {paddingTop: insets.top + SPACING.md}]}>

          <FlatList
            data={purchases}
            refreshControl={<RefreshControl refreshing={loading && purchases.length > 0} onRefresh={load} tintColor={COLORS.accent} />}
            ListHeaderComponent={<>{header}{error && <ErrorState message={error} onRetry={load} />}</>}
            keyExtractor={(item) => item.id}
            showsVerticalScrollIndicator={false}
            contentContainerStyle={{ paddingBottom: SPACING.xl }}
            renderItem={({ item }) => {
              const status = statusFor(item.status);

              return (
                <View style={styles.card}>
                  <View style={styles.cardHeader}>
                    <Text style={styles.cardTitle} >
                      {item.title}
                    </Text>

                    {typeof item.amount === "number" && (
                      <Text style={styles.amount}>₹{item.amount}</Text>
                    )}
                  </View>

                  <Text style={styles.cardScope}>
                    {SCOPE_LABEL[item.scope] ?? item.scope}
                  </Text>

                  <View style={styles.cardFooter}>
                    <Text style={styles.orderId} >
                      Order ID: {item.orderId ?? item.id}
                    </Text>
                    <Text style={styles.date}>{formatDate(item.purchasedAt)}</Text>
                  </View>

                  {item.status === 'success' && <CustomButton title={openingId === item.id ? 'Checking access…' : 'Open purchased content'}
                    disabled={!!openingId} onPress={() => void openContent(item.id)} />}
                  {choices?.id === item.id && choices.destinations.map(destination => <CustomButton key={destination.params.yearId}
                    title={`Open ${destination.label}`} disabled={!!openingId} onPress={() => void openContent(item.id, destination.params.yearId)} />)}
                  {['created','pending','failed','cancelled','duplicate'].includes(item.status || '') && <Text style={styles.cardScope}>Refresh or restore to check this transaction. Do not pay again while it is unresolved.</Text>}
                  <Text style={[styles.statusBadge, { color: status.color }]}>
                    {status.label}
                  </Text>
                </View>
              );
            }}
            ListEmptyComponent={
              loading ? <ActivityIndicator accessibilityLabel="Loading purchases" color={COLORS.accent} /> : error ? null : <EmptyState title="🧾 No purchases yet. Your confirmed purchases will appear here." />
            }
          />
      </View>

      <BottomNav active="MyPurchases" />
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: COLORS.background,
  },

  container: {
    flex: 1,
    backgroundColor: COLORS.background,
    padding: SPACING.lg,
    paddingTop: 60,
  },

  title: {
    fontSize: FONT.title,
    fontWeight: "bold",
    color: COLORS.text,
  },

  subtitle: {
    fontSize: FONT.body,
    color: COLORS.subtitle,
    marginTop: 6,
    marginBottom: SPACING.lg,
  },

  loader: {
    marginTop: 40,
  },

  card: {
    backgroundColor: COLORS.card,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: RADIUS.lg,
    padding: SPACING.md,
    marginBottom: SPACING.md,
    ...SHADOW.card,
  },

  cardHeader: {
    flexDirection: "row",
    flexWrap: "wrap",
    justifyContent: "space-between",
    alignItems: "flex-start",
  },

  cardTitle: {
    flex: 1,
    fontSize: FONT.body,
    fontWeight: "700",
    color: COLORS.text,
    paddingRight: SPACING.sm,
  },

  amount: {
    fontSize: FONT.body,
    fontWeight: "700",
    color: COLORS.accent,
  },

  cardScope: {
    marginTop: 4,
    fontSize: FONT.small,
    color: COLORS.subtitle,
  },

  cardFooter: {
    flexDirection: "row",
    flexWrap: "wrap",
    justifyContent: "space-between",
    alignItems: "center",
    marginTop: SPACING.sm,
  },

  orderId: {
    flex: 1,
    fontSize: FONT.tiny,
    color: COLORS.subtitle,
    paddingRight: SPACING.sm,
  },

  date: {
    fontSize: FONT.tiny,
    color: COLORS.subtitle,
  },

  statusBadge: {
    marginTop: SPACING.xs,
    fontSize: FONT.small,
    fontWeight: "700",
  },
});
