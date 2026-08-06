import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, ActivityIndicator, Pressable } from 'react-native';
import { KeyboardAwareScrollView } from 'react-native-keyboard-controller';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Feather } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import * as Haptics from 'expo-haptics';

import { useTheme } from '@/src/theme/ThemeProvider';
import { useAuth } from '@/src/auth/AuthProvider';
import { Brand } from '@/src/components/Brand';
import { FONTS, SPACING, RADIUS } from '@/src/theme/tokens';

export default function SignupScreen() {
  const { theme, toggle } = useTheme();
  const { signup } = useAuth();
  const router = useRouter();
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async () => {
    if (!email.trim() || !password) {
      setError('Enter your email and password.');
      return;
    }
    if (password.length < 6) {
      setError('Password must be at least 6 characters.');
      return;
    }
    setError(null);
    setBusy(true);
    try {
      await signup(email.trim(), password, name.trim() || undefined);
      Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
      router.replace('/dashboard');
    } catch (e: any) {
      setError(e?.message ?? 'Sign up failed');
    } finally {
      setBusy(false);
    }
  };

  return (
    <SafeAreaView style={[styles.safe, { backgroundColor: theme.bg }]} edges={['top', 'bottom']}>
      <View style={styles.topRow}>
        <Brand size={22} />
        <TouchableOpacity onPress={toggle} style={[styles.themeBtn, { backgroundColor: theme.surface, borderColor: theme.border }]} testID="theme-toggle-btn">
          <Feather name={theme.name === 'dark' ? 'sun' : 'moon'} size={16} color={theme.textSecondary} />
        </TouchableOpacity>
      </View>

      <KeyboardAwareScrollView
        contentContainerStyle={styles.body}
        keyboardShouldPersistTaps="handled"
        bottomOffset={16}
      >
        <Text style={[styles.h1, { color: theme.text, fontFamily: FONTS.displayBold }]}>Create your account</Text>
        <Text style={[styles.sub, { color: theme.textSecondary, fontFamily: FONTS.body }]}>
          Free to start. No credit card needed.
        </Text>

        <View style={styles.field}>
          <Text style={[styles.label, { color: theme.textSecondary, fontFamily: FONTS.bodyMed }]}>Name</Text>
          <TextInput
            testID="signup-name-input"
            value={name}
            onChangeText={setName}
            placeholder="Ada Lovelace"
            placeholderTextColor={theme.textMuted}
            style={[styles.input, { color: theme.text, backgroundColor: theme.surface, borderColor: theme.border, fontFamily: FONTS.body }]}
          />
        </View>

        <View style={styles.field}>
          <Text style={[styles.label, { color: theme.textSecondary, fontFamily: FONTS.bodyMed }]}>Email</Text>
          <TextInput
            testID="signup-email-input"
            value={email}
            onChangeText={setEmail}
            placeholder="you@company.com"
            placeholderTextColor={theme.textMuted}
            autoCapitalize="none"
            keyboardType="email-address"
            autoComplete="email"
            style={[styles.input, { color: theme.text, backgroundColor: theme.surface, borderColor: theme.border, fontFamily: FONTS.body }]}
          />
        </View>

        <View style={styles.field}>
          <Text style={[styles.label, { color: theme.textSecondary, fontFamily: FONTS.bodyMed }]}>Password</Text>
          <TextInput
            testID="signup-password-input"
            value={password}
            onChangeText={setPassword}
            placeholder="At least 6 characters"
            placeholderTextColor={theme.textMuted}
            secureTextEntry
            autoComplete="new-password"
            style={[styles.input, { color: theme.text, backgroundColor: theme.surface, borderColor: theme.border, fontFamily: FONTS.body }]}
          />
        </View>

        {error && (
          <Text testID="signup-error-text" style={[styles.error, { color: theme.danger, fontFamily: FONTS.bodyMed }]}>
            {error}
          </Text>
        )}

        <TouchableOpacity
          testID="signup-submit-button"
          onPress={submit}
          disabled={busy}
          style={[styles.primary, { backgroundColor: theme.brand, opacity: busy ? 0.7 : 1 }]}
        >
          {busy ? (
            <ActivityIndicator color={theme.brandInk} />
          ) : (
            <Text style={[styles.primaryText, { color: theme.brandInk, fontFamily: FONTS.bodyBold }]}>Create account</Text>
          )}
        </TouchableOpacity>

        <Pressable onPress={() => router.push('/login')} style={styles.footer} testID="go-to-login-link">
          <Text style={{ color: theme.textSecondary, fontFamily: FONTS.body }}>Already have an account? </Text>
          <Text style={{ color: theme.brand, fontFamily: FONTS.bodyBold }}>Log in</Text>
        </Pressable>
      </KeyboardAwareScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1 },
  topRow: {
    flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between',
    paddingHorizontal: SPACING.xl, paddingVertical: SPACING.md,
  },
  themeBtn: {
    width: 36, height: 36, borderRadius: RADIUS.md, borderWidth: 1,
    alignItems: 'center', justifyContent: 'center',
  },
  body: { paddingHorizontal: SPACING.xl, paddingTop: SPACING.xl, paddingBottom: SPACING.xxxl },
  h1: { fontSize: 28, marginBottom: SPACING.sm, letterSpacing: -0.5 },
  sub: { fontSize: 14, marginBottom: SPACING.xl },
  field: { marginBottom: SPACING.lg },
  label: { fontSize: 13, marginBottom: 6 },
  input: {
    borderWidth: 1, borderRadius: RADIUS.md, paddingHorizontal: 14, paddingVertical: 12, fontSize: 15,
  },
  error: { fontSize: 13, marginBottom: SPACING.md, marginTop: -4 },
  primary: {
    borderRadius: RADIUS.md, paddingVertical: 14, alignItems: 'center', marginTop: SPACING.sm,
  },
  primaryText: { fontSize: 15 },
  footer: {
    flexDirection: 'row', justifyContent: 'center', alignItems: 'center',
    marginTop: SPACING.xl,
  },
});
