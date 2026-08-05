import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect, useMemo, useState } from 'react';
import { FlatList, Platform, Pressable, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HeaderBar } from '../components/HeaderBar';
import { OrderCard } from '../components/OrderCard';
import { getOrders, saveOrders } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { Order } from '../types';

interface OrdersScreenProps {
  navigation: NativeStackNavigationProp<RootStackParamList, 'Orders'>;
}

export default function OrdersScreen({ navigation }: OrdersScreenProps) {
  const [orders, setOrders] = useState<Order[]>([]);
  const [status, setStatus] = useState<'all' | Order['status']>('all');
  useEffect(() => { getOrders().then(setOrders); }, []);
  const filtered = useMemo(() => orders.filter(order => status === 'all' || order.status === status), [orders, status]);
  const advance = async (order: Order) => {
    const flow: Order['status'][] = ['Pending', 'Paid', 'Fulfilled', 'Shipped', 'Delivered'];
    const index = flow.indexOf(order.status);
    if (index < 0 || index >= flow.length - 1) return;
    const next = orders.map(item => item.id === order.id ? { ...item, status: flow[index + 1], updatedAt: new Date().toISOString() } : item);
    setOrders(next);
    await saveOrders(next);
  };
  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <HeaderBar title="Orders" subtitle="Fulfillment pipeline" actionLabel="New" onAction={() => navigation.navigate('Checkout')} />
      <View style={styles.toolbar}>
        <View style={styles.chips}>
          {(['all', 'Pending', 'Paid', 'Fulfilled', 'Shipped', 'Delivered'] as const).map(option => <Pressable key={option} onPress={() => setStatus(option)} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.chip, status === option && styles.chipActive, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={[styles.chipText, status === option && styles.chipTextActive]}>{option}</Text></Pressable>)}
        </View>
        <Text style={styles.hint}>Tip: tap ••• on an order to advance its lifecycle.</Text>
      </View>
      <FlatList style={styles.list} contentContainerStyle={styles.listContent} data={filtered} keyExtractor={item => item.id} renderItem={({ item }) => <OrderCard order={item} onPress={() => navigation.navigate('OrderDetail', { id: item.id })} onMenu={() => advance(item)} />} ItemSeparatorComponent={() => <View style={styles.gap} />} showsVerticalScrollIndicator={false} removeClippedSubviews={Platform.OS === 'android'} initialNumToRender={10} maxToRenderPerBatch={10} windowSize={5} />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  toolbar: { paddingHorizontal: s(4), paddingVertical: s(3) },
  chips: { flexDirection: 'row', flexWrap: 'wrap' },
  chip: { minHeight: s(9), paddingHorizontal: s(3), borderRadius: s(5), borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, alignItems: 'center', justifyContent: 'center', marginRight: s(2), marginBottom: s(2), backgroundColor: colors.surface },
  chipActive: { backgroundColor: colors.primaryLight, borderColor: colors.primary },
  chipText: { fontFamily: 'Inter-SemiBold', fontSize: 12, lineHeight: 17, fontWeight: '600', letterSpacing: 0.2, color: colors.textSecondary },
  chipTextActive: { color: colors.primaryDark },
  hint: { marginTop: s(1), fontFamily: 'Inter-Regular', fontSize: 12, lineHeight: 17, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  list: { flex: 1 },
  listContent: { paddingHorizontal: s(4), paddingBottom: s(8) },
  gap: { height: s(3) },
  pressed: { opacity: 0.7 },
});
