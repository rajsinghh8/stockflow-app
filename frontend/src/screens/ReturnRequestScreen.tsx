import { RouteProp } from '@react-navigation/native';
import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect, useState } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HeaderBar } from '../components/HeaderBar';
import { createReturn, getOrders } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { Order } from '../types';

interface ReturnRequestScreenProps { navigation: NativeStackNavigationProp<RootStackParamList, 'ReturnRequest'>; route: RouteProp<RootStackParamList, 'ReturnRequest'>; }

export default function ReturnRequestScreen({ navigation, route }: ReturnRequestScreenProps) {
  const [order, setOrder] = useState<Order | null>(null);
  const [qty, setQty] = useState('1');
  const [reason, setReason] = useState('');
  const [error, setError] = useState('');
  useEffect(() => { getOrders().then(all => setOrder(all.find(item => item.id === route.params.orderId) ?? null)); }, [route.params.orderId]);
  const firstLine = order?.lineItems[0];
  const submit = async () => {
    setError('');
    if (!order || order.status !== 'Delivered' || !firstLine) { setError('Only delivered orders can be returned.'); return; }
    const quantity = Number(qty);
    if (!reason.trim() || !Number.isFinite(quantity) || quantity < 1 || quantity > firstLine.quantity) { setError('Enter a reason and a valid quantity within the ordered amount.'); return; }
    await createReturn({ orderId: order.id, customerId: order.customerId, reason, items: [{ lineItemId: firstLine.id, productId: firstLine.productId, productName: firstLine.productName, quantity }] });
    navigation.navigate('Returns');
  };
  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <HeaderBar title="Request return" onBack={() => navigation.goBack()} />
      <KeyboardAvoidingView style={styles.keyboard} behavior={Platform.OS === 'ios' ? 'padding' : 'height'} keyboardVerticalOffset={Platform.OS === 'ios' ? 0 : s(5)}>
        <View style={styles.content}>
          <Text style={styles.title}>{firstLine ? firstLine.productName : 'No returnable line item'}</Text>
          <Text style={styles.subtitle}>Quantity ordered: {firstLine?.quantity ?? 0}</Text>
          <Text style={styles.label}>Return quantity</Text>
          <TextInput style={styles.input} value={qty} onChangeText={setQty} placeholder="1" placeholderTextColor={colors.textDisabled} keyboardType="number-pad" autoCapitalize="none" autoCorrect={false} returnKeyType="next" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          <Text style={styles.label}>Reason</Text>
          <TextInput style={[styles.input, styles.textArea]} value={reason} onChangeText={setReason} placeholder="Why is this being returned?" placeholderTextColor={colors.textDisabled} multiline autoCapitalize="sentences" autoCorrect={false} returnKeyType="done" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          {error ? <Text style={styles.error}>{error}</Text> : null}
          <Pressable onPress={submit} android_ripple={{ color: 'rgba(0,0,0,0.12)' }} style={({ pressed }) => [styles.button, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.buttonText}>Submit return request</Text></Pressable>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  keyboard: { flex: 1 },
  content: { flex: 1, padding: s(4) },
  title: { fontFamily: 'Inter-Bold', fontSize: 22, lineHeight: 26, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  subtitle: { marginTop: s(2), fontFamily: 'Inter-Regular', fontSize: 14, lineHeight: 20, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  label: { marginTop: s(4), marginBottom: s(2), fontFamily: 'Inter-SemiBold', fontSize: 13, lineHeight: 18, fontWeight: '600', letterSpacing: 0.2, color: colors.textPrimary },
  input: { minHeight: s(12), borderRadius: s(2), borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, backgroundColor: colors.surface, paddingHorizontal: s(3), fontFamily: 'Inter-Regular', fontSize: 15, lineHeight: 21, fontWeight: '400', letterSpacing: 0.2, color: colors.textPrimary },
  textArea: { minHeight: s(24), paddingTop: s(3), textAlignVertical: 'top' },
  error: { marginTop: s(3), fontFamily: 'Inter-SemiBold', fontSize: 13, lineHeight: 18, fontWeight: '600', letterSpacing: 0.2, color: colors.error },
  button: { marginTop: s(6), minHeight: s(12), borderRadius: s(2), backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center' },
  buttonText: { fontFamily: 'Inter-Bold', fontSize: 15, lineHeight: 21, fontWeight: '700', letterSpacing: 0.2, color: colors.textInverse },
  pressed: { opacity: 0.7 },
});
