import { useSafeAreaInsets } from 'react-native-safe-area-context';
import React, { useEffect, useRef, useState } from 'react';
import { View, Text, TextInput, StyleSheet, ActivityIndicator, KeyboardAvoidingView, ScrollView } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import useAccountProfile from '../../hooks/useAccountProfile';
import CustomButton from '../../components/CustomButton';
import ErrorState from '../../components/ErrorState';
import { getAuthEpoch, getCurrentUser } from '../../services/authState';
import { changeMyPhone, fetchUserProfile, updateUserProfile, UserProfile } from '../../services/usersService';
import { normalizePhoneNumber } from '../../utils/phone';
import { COLORS } from '../../theme/colors';
import { RADIUS } from '../../theme/radius';
import { SPACING } from '../../theme/spacing';

export default function EditProfileScreen() {
  const resource = useAccountProfile();
  if (resource.loading) return <View style={[styles.container, styles.centered]}><ActivityIndicator accessibilityLabel="Loading profile" color={COLORS.accent} /></View>;
  if (resource.error || !resource.value) return <ScrollView style={styles.container}><ErrorState message={resource.error || 'Profile unavailable.'} onRetry={resource.retry} /></ScrollView>;
  return <ProfileForm key={resource.key} profile={resource.value} />;
}

function ProfileForm({ profile }: { profile: UserProfile }) {
  const insets = useSafeAreaInsets();
  const navigation = useNavigation<any>();
  const [name, setName] = useState(profile.name);
  const [mobile, setMobile] = useState(profile.mobile || '');
  const originalMobile = useRef(profile.mobile || '');
  const [saving, setSaving] = useState(false), [message, setMessage] = useState('');
  const [uncertain, setUncertain] = useState(false);
  const submitting = useRef(false), alive = useRef(true), epoch = useRef(getAuthEpoch());
  useEffect(() => { alive.current = true; return () => { alive.current = false; }; }, []);
  const current = () => alive.current && getCurrentUser()?.id === profile.uid && getAuthEpoch() === epoch.current;
  async function reload() {
    if (submitting.current || !current()) return;
    submitting.current = true; setSaving(true);
    try {
      const value = await fetchUserProfile(profile.uid);
      if (!current()) return;
      if (!value) throw new Error('Profile unavailable.');
      setName(value.name); setMobile(value.mobile || ''); originalMobile.current = value.mobile || '';
      setUncertain(false); setMessage('Saved profile reloaded. Review your details before saving again.');
    } catch { if (current()) setMessage('Could not reload the saved profile. Retry or contact support.'); }
    finally { submitting.current = false; if (current()) setSaving(false); }
  }
  async function save() {
    if (submitting.current || uncertain || !current()) return;
    const cleanName = name.trim(), normalizedMobile = mobile.trim() ? normalizePhoneNumber(mobile) : '';
    if (cleanName.length < 2 || cleanName.length > 120) { setMessage('Enter your full name (2–120 characters).'); return; }
    if (!normalizedMobile && mobile.trim()) { setMessage('Use a mobile number with country code, for example +919876543210.'); return; }
    if (!normalizedMobile && originalMobile.current) { setMessage('To remove a saved mobile number, contact support. Enter a replacement to change it.'); return; }
    submitting.current = true; setSaving(true); setMessage('');
    let nameSaved = false;
    try {
      // profiles.name is authoritative. Auth metadata stays a signup snapshot;
      // no separate Auth write can leave the name half-saved across services.
      await updateUserProfile(profile.uid, { name: cleanName });
      nameSaved = true;
      if (!current()) return;
      if (normalizedMobile && normalizedMobile !== originalMobile.current) {
        const result = await changeMyPhone(normalizedMobile);
        if (!current()) return;
        if (result !== 'ok') {
          const messages = { invalid: 'Check the mobile number format.', rate_limited: 'The phone change limit was reached. Try tomorrow.', unavailable: 'This number cannot be used. Choose another or contact support.' };
          setMessage(`Name saved. Phone not changed. ${messages[result]}`); return;
        }
        originalMobile.current = normalizedMobile;
      }
      setMessage('Profile saved successfully.');
    } catch {
      if (current()) {
        setUncertain(true);
        setMessage(nameSaved ? 'Name saved. Phone update could not be confirmed. Reload saved details before retrying.' : 'Save could not be confirmed. Reload saved details before retrying.');
      }
    } finally { submitting.current = false; if (current()) setSaving(false); }
  }
  return <KeyboardAvoidingView style={styles.container} behavior="height">
    <ScrollView contentContainerStyle={[styles.content, {paddingTop: insets.top + SPACING.lg}]} keyboardShouldPersistTaps="handled">
      <Text accessibilityRole="header" style={styles.title}>Edit Profile</Text>
      <TextInput accessibilityLabel="Full name" style={styles.input} value={name} onChangeText={setName} editable={!saving && !uncertain} maxLength={120} />
      <TextInput accessibilityLabel="Mobile number with country code" style={styles.input} value={mobile} onChangeText={setMobile} keyboardType="phone-pad" editable={!saving && !uncertain} />
      {!!message && <Text accessibilityLiveRegion="polite" style={styles.message}>{message}</Text>}
      {uncertain && <CustomButton title="Reload saved profile" onPress={() => void reload()} disabled={saving} />}
      <CustomButton title={saving ? 'Saving…' : 'Save profile'} onPress={() => void save()} disabled={saving || uncertain} />
      <CustomButton title="Back to profile" onPress={() => navigation.goBack()} disabled={saving} />
    </ScrollView>
  </KeyboardAvoidingView>;
}
const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: COLORS.background },
  content: { flexGrow: 1, width: '100%', maxWidth: 560, alignSelf: 'center', padding: SPACING.lg, justifyContent: 'center' },
  centered: { justifyContent: 'center', alignItems: 'center' },
  title: { fontSize: 24, fontWeight: 'bold', color: COLORS.text, marginBottom: SPACING.xl, textAlign: 'center' },
  message: { color: COLORS.text, fontSize: 16 },
  input: { backgroundColor: COLORS.card, color: COLORS.text, borderRadius: RADIUS.md, minHeight: 48, padding: SPACING.md, fontSize: 16, marginBottom: SPACING.lg, borderWidth: 1, borderColor: COLORS.border },
});
