import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Platform, Pressable, StyleSheet, Text, View } from 'react-native';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { Order } from '../types';
import { formatMoney } from './ProductCard';

interface OrderCardProps {
  order: Order;
  onPress: () => void;
  onMenu: () => void;
}

const statusColor = (status: Order['status']) => {
  if (status === 'Delivered') return colors.success;
  if (status === 'Cancelled' || status === 'Returned') return colors.error;
  if (status === 'Pending') return colors.warning;
  return colors.primary;
};

export function orderTotal(order: Order) {
  return order.lineItems.reduce((sum, item) => sum + item.priceCents * item.quantity, 0) - order.discountCents;
}

export function OrderCard({ order, onPress, onMenu }: OrderCardProps) {
  return (
    <View style={styles.card}>
      <Pressable onPress={onPress} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={StyleSheet.absoluteFillObject} />
      <View pointerEvents="none" style={styles.content}>
        <View style={styles.topRow}>
          <View style={styles.orderIcon}><Ionicons name="receipt-outline" size={s(5)} color={colors.primary} /></View>
          <View style={styles.main}>
            <Text style={styles.title}>Order {order.id.toUpperCase()}</Text>
            <Text style={styles.customer}>{order.customerName} • {order.lineItems.length} line items</Text>
          </View>
          <Text style={styles.total}>{formatMoney(orderTotal(order))}</Text>
        </View>
        <View style={styles.bottomRow}>
          <View style={[styles.badge, { borderColor: statusColor(order.status) }]}><Text style={[styles.badgeText, { color: statusColor(order.status) }]}>{order.status}</Text></View>
          <Text style={styles.date}>{new Date(order.createdAt).toLocaleDateString()}</Text>
        </View>
      </View>
      <Pressable onPress={onMenu} hitSlop={{ top: s(2), bottom: s(2), left: s(2), right: s(2) }} android_ripple={{ color: 'rgba(0,0,0,0.08)', borderless: true }} style={({ pressed }) => [styles.menu, pressed && Platform.OS === 'ios' && styles.pressed]}>
        <Ionicons name="ellipsis-horizontal" size={s(5)} color={colors.textSecondary} />
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  card: { minHeight: s(28), borderRadius: s(3), backgroundColor: colors.card, borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, overflow: 'hidden', ...Platform.select({ ios: { shadowColor: colors.shadowColor, shadowOffset: { width: 0, height: s(1) }, shadowOpacity: 0.08, shadowRadius: s(2) }, android: { elevation: 4 }, default: {} }) },
  content: { padding: s(3), paddingRight: s(12) },
  topRow: { flexDirection: 'row', alignItems: 'center' },
  orderIcon: { width: s(10), height: s(10), borderRadius: s(2), backgroundColor: colors.primaryLight, alignItems: 'center', justifyContent: 'center', marginRight: s(3) },
  main: { flex: 1 },
  title: { fontFamily: 'Inter-SemiBold', fontSize: 16, lineHeight: 22, fontWeight: '600', letterSpacing: 0.2, color: colors.textPrimary },
  customer: { marginTop: s(1), fontFamily: 'Inter-Regular', fontSize: 12, lineHeight: 17, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  total: { fontFamily: 'Inter-Bold', fontSize: 16, lineHeight: 22, fontWeight: '700', letterSpacing: 0.2, color: colors.textPrimary },
  bottomRow: { marginTop: s(3), flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  badge: { paddingHorizontal: s(2), paddingVertical: s(1), borderRadius: s(4), borderWidth: StyleSheet.hairlineWidth },
  badgeText: { fontFamily: 'Inter-SemiBold', fontSize: 11, lineHeight: 15, fontWeight: '600', letterSpacing: 0.2 },
  date: { fontFamily: 'Inter-Regular', fontSize: 12, lineHeight: 17, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  menu: { position: 'absolute', right: s(2), top: s(2), width: s(10), height: s(10), alignItems: 'center', justifyContent: 'center', zIndex: 2 },
  pressed: { opacity: 0.7 },
});
