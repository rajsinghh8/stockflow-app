import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import React, { useState } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { signup } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';

interface SignupScreenProps {
  navigation: NativeStackNavigationProp<RootStackParamList, 'Signup'>;
}

export default function SignupScreen({ navigation }: SignupScreenProps) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const submit = async () => {
    setError('');
    if (!name.trim() || !email.trim() || !password) {
      setError('All fields are required');
      return;
    }
    if (!email.includes('@')) {
      setError('Enter a valid email address');
      return;
    }
    if (password.length < 6) {
      setError('Password must be at least 6 characters');
      return;
    }
    const session = await signup(name.trim(), email.trim(), password);
    if (!session) {
      setError('An account with that email already exists');
      return;
    }
    navigation.reset({ index: 0, routes: [{ name: 'MainTabs' }] });
  };

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <KeyboardAvoidingView style={styles.keyboard} behavior={Platform.OS === 'ios' ? 'padding' : 'height'} keyboardVerticalOffset={Platform.OS === 'ios' ? 0 : s(5)}>
        <View style={styles.content}>
          <Text style={styles.title}>Create account</Text>
          <Text style={styles.subtitle}>Customer accounts can browse products, place orders, and request returns.</Text>
          <Text style={styles.label}>Name</Text>
          <TextInput style={styles.input} value={name} onChangeText={setName} placeholder="Your name" placeholderTextColor={colors.textDisabled} autoCapitalize="words" autoCorrect={false} returnKeyType="next" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          <Text style={styles.label}>Email</Text>
          <TextInput style={styles.input} value={email} onChangeText={setEmail} placeholder="you@example.com" placeholderTextColor={colors.textDisabled} autoCapitalize="none" autoCorrect={false} returnKeyType="next" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          <Text style={styles.label}>Password</Text>
          <TextInput style={styles.input} value={password} onChangeText={setPassword} placeholder="At least 6 characters" placeholderTextColor={colors.textDisabled} secureTextEntry autoCapitalize="none" autoCorrect={false} returnKeyType="done" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          {error ? <Text style={styles.error}>{error}</Text> : null}
          <Pressable onPress={submit} android_ripple={{ color: 'rgba(0,0,0,0.12)' }} style={({ pressed }) => [styles.button, pressed && Platform.OS === 'ios' && styles.pressed]}>
            <Text style={styles.buttonText}>Create account</Text>
          </Pressable>
          <Pressable onPress={() => navigation.goBack()} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.linkButton, pressed && Platform.OS === 'ios' && styles.pressed]}>
            <Text style={styles.linkText}>Back to sign in</Text>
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
  title: { fontFamily: 'Inter-Bold', fontSize: 30, lineHeight: 36, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  subtitle: { marginTop: s(2), marginBottom: s(6), fontFamily: 'Inter-Regular', fontSize: 15, lineHeight: 21, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  label: { marginTop: s(4), marginBottom: s(2), fontFamily: 'Inter-SemiBold', fontSize: 13, lineHeight: 18, fontWeight: '600', letterSpacing: 0.2, color: colors.textPrimary },
  input: { minHeight: s(12), borderRadius: s(2), borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, paddingHorizontal: s(3), backgroundColor: colors.surface, fontFamily: 'Inter-Regular', fontSize: 15, lineHeight: 21, fontWeight: '400', letterSpacing: 0.2, color: colors.textPrimary },
  error: { marginTop: s(3), fontFamily: 'Inter-SemiBold', fontSize: 13, lineHeight: 18, fontWeight: '600', letterSpacing: 0.2, color: colors.error },
  button: { marginTop: s(6), minHeight: s(12), borderRadius: s(2), backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center' },
  buttonText: { fontFamily: 'Inter-Bold', fontSize: 15, lineHeight: 21, fontWeight: '700', letterSpacing: 0.2, color: colors.textInverse },
  linkButton: { minHeight: s(12), alignItems: 'center', justifyContent: 'center', marginTop: s(2) },
  linkText: { fontFamily: 'Inter-SemiBold', fontSize: 14, lineHeight: 20, fontWeight: '600', letterSpacing: 0.2, color: colors.primary },
  pressed: { opacity: 0.7 },
});
