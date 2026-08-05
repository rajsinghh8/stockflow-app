import { StatusBar } from 'expo-status-bar';
import React, { useEffect, useState } from 'react';
import { FlatList, Platform, Pressable, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HeaderBar } from '../components/HeaderBar';
import { createDiscount, getDiscounts, saveDiscounts } from '../data/store';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { DiscountCode } from '../types';

export default function DiscountsScreen() {
  const [items, setItems] = useState<DiscountCode[]>([]);
  useEffect(() => { getDiscounts().then(setItems); }, []);
  const toggle = async (code: DiscountCode) => {
    const next = items.map(item => item.id === code.id ? { ...item, active: !item.active } : item);
    setItems(next);
    await saveDiscounts(next);
  };
  const add = async () => {
    const created = await createDiscount({ code: `SAVE${items.length + 5}`, type: 'percentage', value: 5, expirationDate: '2027-12-31', usageLimit: 50, active: true });
    setItems(prev => [created, ...prev]);
  };
  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <HeaderBar title="Discounts" subtitle="Usage limits and active codes" actionLabel="Add" onAction={add} />
      <FlatList style={styles.list} contentContainerStyle={styles.content} data={items} keyExtractor={item => item.id} renderItem={({ item }) => <View style={styles.card}><View style={styles.info}><Text style={styles.code}>{item.code}</Text><Text style={styles.meta}>{item.type === 'percentage' ? `${item.value}% off` : `$${(item.value / 100).toFixed(2)} off`} • {item.timesUsed}/{item.usageLimit} used</Text><Text style={styles.meta}>Expires {new Date(item.expirationDate).toLocaleDateString()}</Text></View><Pressable onPress={() => toggle(item)} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.toggle, item.active && styles.toggleActive, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={[styles.toggleText, item.active && styles.toggleTextActive]}>{item.active ? 'Active' : 'Off'}</Text></Pressable></View>} ItemSeparatorComponent={() => <View style={styles.gap} />} showsVerticalScrollIndicator={false} removeClippedSubviews={Platform.OS === 'android'} initialNumToRender={10} maxToRenderPerBatch={10} windowSize={5} />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  list: { flex: 1 },
  content: { padding: s(4), paddingBottom: s(8) },
  card: { minHeight: s(22), padding: s(3), borderRadius: s(3), backgroundColor: colors.surface, borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  info: { flex: 1, marginRight: s(3) },
  code: { fontFamily: 'Inter-Bold', fontSize: 17, lineHeight: 20, fontWeight: '700', letterSpacing: 1.2, color: colors.textPrimary },
  meta: { marginTop: s(1), fontFamily: 'Inter-Regular', fontSize: 12, lineHeight: 17, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  toggle: { minHeight: s(10), paddingHorizontal: s(3), borderRadius: s(5), backgroundColor: colors.border, alignItems: 'center', justifyContent: 'center' },
  toggleActive: { backgroundColor: colors.primaryLight },
  toggleText: { fontFamily: 'Inter-Bold', fontSize: 12, lineHeight: 17, fontWeight: '700', letterSpacing: 0.2, color: colors.textSecondary },
  toggleTextActive: { color: colors.primaryDark },
  gap: { height: s(3) },
  pressed: { opacity: 0.7 },
});
