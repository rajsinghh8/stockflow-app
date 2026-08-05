import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import React, { useState } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { login } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';

interface LoginScreenProps {
  navigation: NativeStackNavigationProp<RootStackParamList, 'Login'>;
}

export default function LoginScreen({ navigation }: LoginScreenProps) {
  const [email, setEmail] = useState('admin@stockflow.test');
  const [password, setPassword] = useState('password123');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    setBusy(true);
    setError('');
    const session = await login(email.trim(), password);
    setBusy(false);
    if (!session) {
      setError('Invalid email or password');
      return;
    }
    navigation.reset({ index: 0, routes: [{ name: 'MainTabs' }] });
  };

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <KeyboardAvoidingView style={styles.keyboard} behavior={Platform.OS === 'ios' ? 'padding' : 'height'} keyboardVerticalOffset={Platform.OS === 'ios' ? 0 : s(5)}>
        <View style={styles.content}>
          <View style={styles.logo}><Text style={styles.logoText}>SF</Text></View>
          <Text style={styles.title}>StockFlow</Text>
          <Text style={styles.subtitle}>Inventory, orders, and returns for retail teams.</Text>
          <Text style={styles.label}>Email</Text>
          <TextInput style={styles.input} value={email} onChangeText={setEmail} placeholder="admin@stockflow.test" placeholderTextColor={colors.textDisabled} autoCapitalize="none" autoCorrect={false} returnKeyType="next" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          <Text style={styles.label}>Password</Text>
          <TextInput style={styles.input} value={password} onChangeText={setPassword} placeholder="password123" placeholderTextColor={colors.textDisabled} secureTextEntry autoCapitalize="none" autoCorrect={false} returnKeyType="done" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          {error ? <Text style={styles.error}>{error}</Text> : null}
          <Pressable onPress={submit} disabled={busy} android_ripple={{ color: 'rgba(0,0,0,0.12)' }} style={({ pressed }) => [styles.button, pressed && Platform.OS === 'ios' && styles.pressed, busy && styles.disabled]}>
            <Text style={styles.buttonText}>{busy ? 'Signing in...' : 'Sign in'}</Text>
          </Pressable>
          <Pressable onPress={() => navigation.navigate('Signup')} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.linkButton, pressed && Platform.OS === 'ios' && styles.pressed]}>
            <Text style={styles.linkText}>Create customer account</Text>
          </Pressable>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  keyboard: { flex: 1 },
  content: { flex: 1, paddingHorizontal: s(6), justifyContent: 'center' },
  logo: { width: s(16), height: s(16), borderRadius: s(8), backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center', marginBottom: s(5) },
  logoText: { fontFamily: 'Inter-Bold', fontSize: 22, lineHeight: 26, fontWeight: '700', letterSpacing: -0.5, color: colors.textInverse },
  title: { fontFamily: 'Inter-Bold', fontSize: 32, lineHeight: 38, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  subtitle: { marginTop: s(2), marginBottom: s(8), fontFamily: 'Inter-Regular', fontSize: 15, lineHeight: 21, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  label: { marginTop: s(4), marginBottom: s(2), fontFamily: 'Inter-SemiBold', fontSize: 13, lineHeight: 18, fontWeight: '600', letterSpacing: 0.2, color: colors.textPrimary },
  input: { minHeight: s(12), borderRadius: s(2), borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, paddingHorizontal: s(3), backgroundColor: colors.surface, fontFamily: 'Inter-Regular', fontSize: 15, lineHeight: 21, fontWeight: '400', letterSpacing: 0.2, color: colors.textPrimary },
  error: { marginTop: s(3), fontFamily: 'Inter-SemiBold', fontSize: 13, lineHeight: 18, fontWeight: '600', letterSpacing: 0.2, color: colors.error },
  button: { marginTop: s(6), minHeight: s(12), borderRadius: s(2), backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center' },
  buttonText: { fontFamily: 'Inter-Bold', fontSize: 15, lineHeight: 21, fontWeight: '700', letterSpacing: 0.2, color: colors.textInverse },
  linkButton: { minHeight: s(12), alignItems: 'center', justifyContent: 'center', marginTop: s(2) },
  linkText: { fontFamily: 'Inter-SemiBold', fontSize: 14, lineHeight: 20, fontWeight: '600', letterSpacing: 0.2, color: colors.primary },
  disabled: { backgroundColor: colors.textDisabled },
  pressed: { opacity: 0.7 },
});
