import { RouteProp } from '@react-navigation/native';
import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect, useState } from 'react';
import { FlatList, Platform, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HeaderBar } from '../components/HeaderBar';
import { orderTotal } from '../components/OrderCard';
import { formatMoney } from '../components/ProductCard';
import { getOrders, getProducts, saveOrders, saveProducts } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { Order } from '../types';

interface OrderDetailScreenProps {
  navigation: NativeStackNavigationProp<RootStackParamList, 'OrderDetail'>;
  route: RouteProp<RootStackParamList, 'OrderDetail'>;
}

export default function OrderDetailScreen({ navigation, route }: OrderDetailScreenProps) {
  const [orders, setOrders] = useState<Order[]>([]);
  const order = orders.find(item => item.id === route.params.id);
  useEffect(() => { getOrders().then(setOrders); }, [route.params.id]);

  const cancelOrder = async () => {
    if (!order || !['Pending', 'Paid'].includes(order.status)) return;
    const products = await getProducts();
    const restocked = products.map(product => {
      const line = order.lineItems.find(item => item.productId === product.id);
      return line ? { ...product, quantityInStock: product.quantityInStock + line.quantity } : product;
    });
    const nextOrders = orders.map(item => item.id === order.id ? { ...item, status: 'Cancelled' as const, updatedAt: new Date().toISOString() } : item);
    setOrders(nextOrders);
    await saveProducts(restocked);
    await saveOrders(nextOrders);
  };

  if (!order) return <SafeAreaView style={styles.safe}><StatusBar style="dark" /><HeaderBar title="Order" onBack={() => navigation.goBack()} /><Text style={styles.missing}>Order not found</Text></SafeAreaView>;

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <HeaderBar title={`Order ${order.id.toUpperCase()}`} subtitle={order.status} onBack={() => navigation.goBack()} />
      <ScrollView style={styles.scroll} contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.summary}><Text style={styles.total}>{formatMoney(orderTotal(order))}</Text><Text style={styles.address}>{order.customerName}</Text><Text style={styles.address}>{order.shippingAddress}</Text></View>
        <Text style={styles.sectionTitle}>Line items</Text>
        <FlatList data={order.lineItems} keyExtractor={item => item.id} scrollEnabled={false} renderItem={({ item }) => <View style={styles.lineRow}><View style={styles.lineInfo}><Text style={styles.lineName}>{item.productName}</Text><Text style={styles.lineSku}>{item.sku} • Qty {item.quantity}</Text></View><Text style={styles.linePrice}>{formatMoney(item.priceCents * item.quantity)}</Text></View>} ItemSeparatorComponent={() => <View style={styles.separator} />} showsVerticalScrollIndicator={false} removeClippedSubviews={Platform.OS === 'android'} initialNumToRender={10} maxToRenderPerBatch={10} windowSize={5} />
        <Text style={styles.discount}>Discount: {formatMoney(order.discountCents)}</Text>
        <Pressable onPress={cancelOrder} disabled={!['Pending', 'Paid'].includes(order.status)} android_ripple={{ color: 'rgba(0,0,0,0.12)' }} style={({ pressed }) => [styles.cancelButton, !['Pending', 'Paid'].includes(order.status) && styles.disabled, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.cancelText}>Cancel and restore stock</Text></Pressable>
        {order.status === 'Delivered' ? <Pressable onPress={() => navigation.navigate('ReturnRequest', { orderId: order.id })} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.returnButton, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.returnText}>Request return</Text></Pressable> : null}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  scroll: { flex: 1 },
  content: { padding: s(4), paddingBottom: s(8) },
  summary: { padding: s(4), borderRadius: s(3), backgroundColor: colors.surface, borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border },
  total: { fontFamily: 'Inter-Bold', fontSize: 30, lineHeight: 36, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  address: { marginTop: s(2), fontFamily: 'Inter-Regular', fontSize: 14, lineHeight: 20, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  sectionTitle: { marginTop: s(5), marginBottom: s(3), fontFamily: 'Inter-Bold', fontSize: 18, lineHeight: 22, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  lineRow: { minHeight: s(16), backgroundColor: colors.surface, padding: s(3), flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  lineInfo: { flex: 1 },
  lineName: { fontFamily: 'Inter-SemiBold', fontSize: 14, lineHeight: 20, fontWeight: '600', letterSpacing: 0.2, color: colors.textPrimary },
  lineSku: { marginTop: s(1), fontFamily: 'Inter-Regular', fontSize: 12, lineHeight: 17, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  linePrice: { fontFamily: 'Inter-Bold', fontSize: 14, lineHeight: 20, fontWeight: '700', letterSpacing: 0.2, color: colors.textPrimary },
  separator: { height: StyleSheet.hairlineWidth, backgroundColor: colors.border },
  discount: { marginTop: s(4), fontFamily: 'Inter-SemiBold', fontSize: 14, lineHeight: 20, fontWeight: '600', letterSpacing: 0.2, color: colors.textSecondary },
  cancelButton: { marginTop: s(5), minHeight: s(12), borderRadius: s(2), backgroundColor: colors.error, alignItems: 'center', justifyContent: 'center' },
  cancelText: { fontFamily: 'Inter-Bold', fontSize: 14, lineHeight: 20, fontWeight: '700', letterSpacing: 0.2, color: colors.textInverse },
  returnButton: { marginTop: s(3), minHeight: s(12), borderRadius: s(2), backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center' },
  returnText: { fontFamily: 'Inter-Bold', fontSize: 14, lineHeight: 20, fontWeight: '700', letterSpacing: 0.2, color: colors.textInverse },
  disabled: { backgroundColor: colors.textDisabled },
  missing: { padding: s(4), fontFamily: 'Inter-SemiBold', fontSize: 16, lineHeight: 22, fontWeight: '600', letterSpacing: 0.2, color: colors.error },
  pressed: { opacity: 0.7 },
});
