import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect, useMemo, useState } from 'react';
import { FlatList, KeyboardAvoidingView, Platform, Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HeaderBar } from '../components/HeaderBar';
import { formatMoney } from '../components/ProductCard';
import { getDiscounts, getOrders, getProducts, saveDiscounts, saveOrders, saveProducts } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { DiscountCode, Order, Product } from '../types';

interface CheckoutScreenProps { navigation: NativeStackNavigationProp<RootStackParamList, 'Checkout'>; }

type Cart = Record<string, number>;

export default function CheckoutScreen({ navigation }: CheckoutScreenProps) {
  const [products, setProducts] = useState<Product[]>([]);
  const [cart, setCart] = useState<Cart>({});
  const [code, setCode] = useState('');
  const [message, setMessage] = useState('');
  const [discount, setDiscount] = useState<DiscountCode | null>(null);
  useEffect(() => { getProducts().then(all => setProducts(all.filter(p => p.status === 'active'))); }, []);
  const selected = products.filter(p => (cart[p.id] ?? 0) > 0);
  const subtotal = useMemo(() => selected.reduce((sum, product) => sum + product.priceCents * (cart[product.id] ?? 0), 0), [selected, cart]);
  const discountCents = discount ? Math.min(subtotal, discount.type === 'percentage' ? Math.round(subtotal * discount.value / 100) : discount.value) : 0;
  const setQty = (id: string, delta: number) => setCart(prev => ({ ...prev, [id]: Math.max(0, (prev[id] ?? 0) + delta) }));
  const applyCode = async () => {
    const all = await getDiscounts();
    const match = all.find(item => item.code.toUpperCase() === code.trim().toUpperCase());
    if (!match || !match.active || new Date(match.expirationDate) < new Date() || match.timesUsed >= match.usageLimit) {
      setDiscount(null);
      setMessage('Discount code is expired, inactive, or exhausted.');
      return;
    }
    setDiscount(match);
    setMessage(`${match.code} applied.`);
  };
  const placeOrder = async () => {
    setMessage('');
    if (selected.length === 0) { setMessage('Add at least one product.'); return; }
    const insufficient = selected.find(product => (cart[product.id] ?? 0) > product.quantityInStock);
    if (insufficient) { setMessage(`${insufficient.name} does not have enough available stock.`); return; }
    const orders = await getOrders();
    const nextProducts = products.map(product => ({ ...product, quantityInStock: product.quantityInStock - (cart[product.id] ?? 0) }));
    const newOrder: Order = { id: `o${Date.now()}`, customerId: 'u3', customerName: 'Customer Casey', lineItems: selected.map(product => ({ id: `li${product.id}${Date.now()}`, productId: product.id, productName: product.name, sku: product.sku, quantity: cart[product.id] ?? 0, priceCents: product.priceCents })), discountCode: discount?.code, discountCents, status: 'Paid', shippingAddress: '14 Market Street, Austin, TX', createdAt: new Date().toISOString(), updatedAt: new Date().toISOString() };
    if (discount) {
      const allDiscounts = await getDiscounts();
      await saveDiscounts(allDiscounts.map(item => item.id === discount.id ? { ...item, timesUsed: item.timesUsed + 1 } : item));
    }
    await saveProducts(nextProducts);
    await saveOrders([newOrder, ...orders]);
    navigation.navigate('OrderDetail', { id: newOrder.id });
  };
  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <HeaderBar title="Checkout" subtitle="Mock paid order with stock validation" onBack={() => navigation.goBack()} />
      <KeyboardAvoidingView style={styles.keyboard} behavior={Platform.OS === 'ios' ? 'padding' : 'height'} keyboardVerticalOffset={Platform.OS === 'ios' ? 0 : s(5)}>
        <FlatList style={styles.list} contentContainerStyle={styles.content} data={products} keyExtractor={item => item.id} renderItem={({ item }) => <View style={styles.row}><View style={styles.info}><Text style={styles.name}>{item.name}</Text><Text style={styles.stock}>{formatMoney(item.priceCents)} • {item.quantityInStock} available</Text></View><View style={styles.qty}><Pressable onPress={() => setQty(item.id, -1)} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.qtyBtn, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.qtyText}>-</Text></Pressable><Text style={styles.count}>{cart[item.id] ?? 0}</Text><Pressable onPress={() => setQty(item.id, 1)} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.qtyBtn, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.qtyText}>+</Text></Pressable></View></View>} ItemSeparatorComponent={() => <View style={styles.separator} />} ListFooterComponent={<View style={styles.footer}><TextInput style={styles.input} value={code} onChangeText={setCode} placeholder="Discount code" placeholderTextColor={colors.textDisabled} autoCapitalize="characters" autoCorrect={false} returnKeyType="done" underlineColorAndroid="transparent" selectionColor={colors.primary} /><Pressable onPress={applyCode} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.apply, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.applyText}>Apply</Text></Pressable><Text style={styles.total}>Total {formatMoney(subtotal - discountCents)}</Text>{message ? <Text style={styles.message}>{message}</Text> : null}<Pressable onPress={placeOrder} android_ripple={{ color: 'rgba(0,0,0,0.12)' }} style={({ pressed }) => [styles.place, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.placeText}>Place paid order</Text></Pressable></View>} showsVerticalScrollIndicator={false} removeClippedSubviews={Platform.OS === 'android'} initialNumToRender={10} maxToRenderPerBatch={10} windowSize={5} />
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  keyboard: { flex: 1 },
  list: { flex: 1 },
  content: { padding: s(4), paddingBottom: s(8) },
  row: { minHeight: s(18), backgroundColor: colors.surface, padding: s(3), flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  info: { flex: 1 },
  name: { fontFamily: 'Inter-SemiBold', fontSize: 14, lineHeight: 20, fontWeight: '600', letterSpacing: 0.2, color: colors.textPrimary },
  stock: { marginTop: s(1), fontFamily: 'Inter-Regular', fontSize: 12, lineHeight: 17, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  qty: { flexDirection: 'row', alignItems: 'center' },
  qtyBtn: { width: s(9), height: s(9), borderRadius: s(2), backgroundColor: colors.primaryLight, alignItems: 'center', justifyContent: 'center' },
  qtyText: { fontFamily: 'Inter-Bold', fontSize: 18, lineHeight: 22, fontWeight: '700', letterSpacing: 0.2, color: colors.primaryDark },
  count: { width: s(10), textAlign: 'center', fontFamily: 'Inter-Bold', fontSize: 14, lineHeight: 20, fontWeight: '700', letterSpacing: 0.2, color: colors.textPrimary },
  separator: { height: StyleSheet.hairlineWidth, backgroundColor: colors.border },
  footer: { paddingTop: s(5) },
  input: { minHeight: s(12), borderRadius: s(2), borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, backgroundColor: colors.surface, paddingHorizontal: s(3), fontFamily: 'Inter-Regular', fontSize: 15, lineHeight: 21, fontWeight: '400', letterSpacing: 0.2, color: colors.textPrimary },
  apply: { marginTop: s(3), minHeight: s(11), borderRadius: s(2), backgroundColor: colors.primaryLight, alignItems: 'center', justifyContent: 'center' },
  applyText: { fontFamily: 'Inter-Bold', fontSize: 14, lineHeight: 20, fontWeight: '700', letterSpacing: 0.2, color: colors.primaryDark },
  total: { marginTop: s(5), fontFamily: 'Inter-Bold', fontSize: 24, lineHeight: 29, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  message: { marginTop: s(2), fontFamily: 'Inter-SemiBold', fontSize: 13, lineHeight: 18, fontWeight: '600', letterSpacing: 0.2, color: colors.info },
  place: { marginTop: s(4), minHeight: s(12), borderRadius: s(2), backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center' },
  placeText: { fontFamily: 'Inter-Bold', fontSize: 15, lineHeight: 21, fontWeight: '700', letterSpacing: 0.2, color: colors.textInverse },
  pressed: { opacity: 0.7 },
});
