import { Text, TouchableOpacity, View, StyleSheet } from 'react-native';
import { COLORS } from '../theme/colors';
/** Compact section error: successful sibling sections stay visible. */
export default function SectionFeedback({ title, error, onRetry, busy = false }: {
  title: string; error: unknown; onRetry: () => void; busy?: boolean;
}) {
  if (!error) return null;
  return <View style={styles.notice}>
    <Text accessibilityRole="alert" style={styles.text}>{title} could not be refreshed. Previously loaded information may be out of date.</Text>
    <TouchableOpacity accessibilityRole="button" accessibilityLabel={`Retry ${title}`} accessibilityState={{ disabled: busy, busy }}
      disabled={busy} onPress={onRetry} style={styles.button}>
      <Text style={styles.text}>{busy ? 'Refreshing…' : 'Try again'}</Text>
    </TouchableOpacity>
  </View>;
}
const styles = StyleSheet.create({
  notice: { padding: 12, marginBottom: 12, borderWidth: 1, borderColor: COLORS.border, borderRadius: 12, backgroundColor: COLORS.card },
  text: { color: COLORS.text, fontSize: 14, flexShrink: 1 },
  button: { minHeight: 48, minWidth: 48, justifyContent: 'center', alignSelf: 'flex-start', paddingHorizontal: 12 },
});
