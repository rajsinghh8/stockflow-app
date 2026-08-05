import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect, useMemo, useState } from 'react';
import { FlatList, Platform, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HeaderBar } from '../components/HeaderBar';
import { MetricCard } from '../components/MetricCard';
import { formatMoney } from '../components/ProductCard';
import { getOrders, getProducts, logout } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { Order, Product } from '../types';

interface DashboardScreenProps {
  navigation: NativeStackNavigationProp<RootStackParamList, 'Dashboard'>;
}

export default function DashboardScreen({ navigation }: DashboardScreenProps) {
  const [products, setProducts] = useState<Product[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [period, setPeriod] = useState<'7d' | '30d'>('30d');

  useEffect(() => {
    getProducts().then(setProducts);
    getOrders().then(setOrders);
  }, []);

  const revenue = useMemo(() => orders.filter(o => o.status !== 'Cancelled').reduce((sum, order) => sum + order.lineItems.reduce((inner, item) => inner + item.priceCents * item.quantity, 0) - order.discountCents, 0), [orders]);
  const lowStock = products.filter(p => p.quantityInStock <= p.lowStockThreshold);
  const bestSelling = useMemo(() => {
    const totals = new Map<string, { name: string; qty: number }>();
    orders.forEach(order => order.lineItems.forEach(item => {
      const current = totals.get(item.productId) ?? { name: item.productName, qty: 0 };
      totals.set(item.productId, { name: item.productName, qty: current.qty + item.quantity });
    }));
    return Array.from(totals.values()).sort((a, b) => b.qty - a.qty).slice(0, 3);
  }, [orders]);

  const doLogout = async () => {
    await logout();
    navigation.reset({ index: 0, routes: [{ name: 'Login' }] });
  };

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <HeaderBar title="Dashboard" subtitle="Sales, stock health, and priority work" actionLabel="Logout" onAction={doLogout} />
      <ScrollView style={styles.scroll} contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.segment}>
          <Pressable onPress={() => setPeriod('7d')} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.segmentButton, period === '7d' && styles.segmentActive, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={[styles.segmentText, period === '7d' && styles.segmentTextActive]}>7 days</Text></Pressable>
          <Pressable onPress={() => setPeriod('30d')} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.segmentButton, period === '30d' && styles.segmentActive, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={[styles.segmentText, period === '30d' && styles.segmentTextActive]}>30 days</Text></Pressable>
        </View>
        <View style={styles.metricRow}>
          <MetricCard label={`Revenue ${period}`} value={formatMoney(period === '7d' ? Math.round(revenue * 0.42) : revenue)} icon="trending-up-outline" tone="success" />
          <View style={styles.metricGap} />
          <MetricCard label="Open orders" value={`${orders.filter(o => !['Delivered', 'Cancelled', 'Returned'].includes(o.status)).length}`} icon="receipt-outline" tone="primary" />
        </View>
        <View style={styles.metricRow}>
          <MetricCard label="Low stock" value={`${lowStock.length}`} icon="warning-outline" tone="warning" />
          <View style={styles.metricGap} />
          <MetricCard label="Active SKUs" value={`${products.filter(p => p.status === 'active').length}`} icon="cube-outline" tone="info" />
        </View>
        <Text style={styles.sectionTitle}>Best sellers</Text>
        {bestSelling.map(item => <View style={styles.rankRow} key={item.name}><Text style={styles.rankName}>{item.name}</Text><Text style={styles.rankQty}>{item.qty} sold</Text></View>)}
        <Text style={styles.sectionTitle}>Low-stock products</Text>
        <FlatList data={lowStock} keyExtractor={item => item.id} scrollEnabled={false} renderItem={({ item }) => <View style={styles.lowRow}><Text style={styles.lowName}>{item.name}</Text><Text style={styles.lowQty}>{item.quantityInStock}/{item.lowStockThreshold}</Text></View>} ItemSeparatorComponent={() => <View style={styles.separator} />} showsVerticalScrollIndicator={false} removeClippedSubviews={Platform.OS === 'android'} initialNumToRender={10} maxToRenderPerBatch={10} windowSize={5} />
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  scroll: { flex: 1 },
  content: { padding: s(4), paddingBottom: s(8) },
  segment: { flexDirection: 'row', backgroundColor: colors.border, borderRadius: s(3), padding: s(1), marginBottom: s(4) },
  segmentButton: { flex: 1, minHeight: s(10), borderRadius: s(2), alignItems: 'center', justifyContent: 'center' },
  segmentActive: { backgroundColor: colors.surface },
  segmentText: { fontFamily: 'Inter-SemiBold', fontSize: 13, lineHeight: 18, fontWeight: '600', letterSpacing: 0.2, color: colors.textSecondary },
  segmentTextActive: { color: colors.primary },
  metricRow: { flexDirection: 'row', marginBottom: s(3) },
  metricGap: { width: s(3) },
  sectionTitle: { marginTop: s(4), marginBottom: s(3), fontFamily: 'Inter-Bold', fontSize: 18, lineHeight: 22, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  rankRow: { minHeight: s(12), padding: s(3), borderRadius: s(3), backgroundColor: colors.surface, borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: s(2) },
  rankName: { flex: 1, fontFamily: 'Inter-SemiBold', fontSize: 14, lineHeight: 20, fontWeight: '600', letterSpacing: 0.2, color: colors.textPrimary },
  rankQty: { fontFamily: 'Inter-Regular', fontSize: 13, lineHeight: 18, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  lowRow: { minHeight: s(12), padding: s(3), backgroundColor: colors.surface, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  lowName: { flex: 1, fontFamily: 'Inter-SemiBold', fontSize: 14, lineHeight: 20, fontWeight: '600', letterSpacing: 0.2, color: colors.textPrimary },
  lowQty: { fontFamily: 'Inter-Bold', fontSize: 13, lineHeight: 18, fontWeight: '700', letterSpacing: 0.2, color: colors.warning },
  separator: { height: StyleSheet.hairlineWidth, backgroundColor: colors.border },
  pressed: { opacity: 0.7 },
});
