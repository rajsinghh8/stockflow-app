import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Platform, Pressable, StyleSheet, Text, View } from 'react-native';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { Product } from '../types';

interface ProductCardProps {
  product: Product;
  onPress: () => void;
  onMenu: () => void;
}

export function formatMoney(cents: number) {
  return `$${(cents / 100).toFixed(2)}`;
}

export function ProductCard({ product, onPress, onMenu }: ProductCardProps) {
  const low = product.quantityInStock <= product.lowStockThreshold;
  return (
    <View style={styles.card}>
      <Pressable onPress={onPress} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={StyleSheet.absoluteFillObject} />
      <View pointerEvents="none" style={styles.content}>
        <View style={styles.iconBox}>
          <Ionicons name="cube-outline" size={s(6)} color={colors.primary} />
        </View>
        <View style={styles.info}>
          <Text style={styles.name}>{product.name}</Text>
          <Text style={styles.sku}>{product.sku}</Text>
          <View style={styles.row}>
            <Text style={styles.price}>{formatMoney(product.priceCents)}</Text>
            <View style={[styles.badge, low ? styles.lowBadge : styles.stockBadge]}>
              <Text style={[styles.badgeText, low ? styles.lowText : styles.stockText]}>{product.quantityInStock} in stock</Text>
            </View>
          </View>
        </View>
      </View>
      <Pressable onPress={onMenu} hitSlop={{ top: s(2), bottom: s(2), left: s(2), right: s(2) }} android_ripple={{ color: 'rgba(0,0,0,0.08)', borderless: true }} style={({ pressed }) => [styles.menu, pressed && Platform.OS === 'ios' && styles.pressed]}>
        <Ionicons name="ellipsis-horizontal" size={s(5)} color={colors.textSecondary} />
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  card: { minHeight: s(26), borderRadius: s(3), backgroundColor: colors.card, borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, overflow: 'hidden', ...Platform.select({ ios: { shadowColor: colors.shadowColor, shadowOffset: { width: 0, height: s(1) }, shadowOpacity: 0.08, shadowRadius: s(2) }, android: { elevation: 4 }, default: {} }) },
  content: { flexDirection: 'row', padding: s(3), paddingRight: s(12), alignItems: 'center' },
  iconBox: { width: s(12), height: s(12), borderRadius: s(3), backgroundColor: colors.primaryLight, alignItems: 'center', justifyContent: 'center', marginRight: s(3) },
  info: { flex: 1 },
  name: { fontFamily: 'Inter-SemiBold', fontSize: 16, lineHeight: 22, fontWeight: '600', letterSpacing: 0.2, color: colors.textPrimary },
  sku: { marginTop: s(1), fontFamily: 'Inter-Regular', fontSize: 12, lineHeight: 17, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  row: { marginTop: s(2), flexDirection: 'row', alignItems: 'center' },
  price: { fontFamily: 'Inter-Bold', fontSize: 15, lineHeight: 21, fontWeight: '700', letterSpacing: 0.2, color: colors.textPrimary, marginRight: s(2) },
  badge: { paddingHorizontal: s(2), paddingVertical: s(1), borderRadius: s(4) },
  stockBadge: { backgroundColor: colors.primaryLight },
  lowBadge: { backgroundColor: colors.background },
  badgeText: { fontFamily: 'Inter-SemiBold', fontSize: 11, lineHeight: 15, fontWeight: '600', letterSpacing: 0.2 },
  stockText: { color: colors.primaryDark },
  lowText: { color: colors.warning },
  menu: { position: 'absolute', right: s(2), top: s(2), width: s(10), height: s(10), alignItems: 'center', justifyContent: 'center', zIndex: 2 },
  pressed: { opacity: 0.7 },
});
