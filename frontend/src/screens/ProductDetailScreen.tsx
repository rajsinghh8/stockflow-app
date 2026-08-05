import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { RouteProp } from '@react-navigation/native';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect, useState } from 'react';
import { Platform, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HeaderBar } from '../components/HeaderBar';
import { formatMoney } from '../components/ProductCard';
import { getProducts, updateProduct } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { Product } from '../types';

interface ProductDetailScreenProps {
  navigation: NativeStackNavigationProp<RootStackParamList, 'ProductDetail'>;
  route: RouteProp<RootStackParamList, 'ProductDetail'>;
}

export default function ProductDetailScreen({ navigation, route }: ProductDetailScreenProps) {
  const [product, setProduct] = useState<Product | null>(null);
  useEffect(() => { getProducts().then(all => setProduct(all.find(item => item.id === route.params.id) ?? null)); }, [route.params.id]);

  const adjustStock = async (delta: number) => {
    if (!product) return;
    const updated = { ...product, quantityInStock: Math.max(0, product.quantityInStock + delta) };
    setProduct(updated);
    await updateProduct(product.id, { quantityInStock: updated.quantityInStock });
  };

  if (!product) {
    return <SafeAreaView style={styles.safe}><StatusBar style="dark" /><HeaderBar title="Product" onBack={() => navigation.goBack()} /><Text style={styles.missing}>Product not found</Text></SafeAreaView>;
  }

  const low = product.quantityInStock <= product.lowStockThreshold;
  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <HeaderBar title={product.name} subtitle={product.sku} onBack={() => navigation.goBack()} actionLabel="Edit" onAction={() => navigation.navigate('ProductForm', { id: product.id })} />
      <ScrollView style={styles.scroll} contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.hero}><Text style={styles.heroText}>{product.name.slice(0, 2).toUpperCase()}</Text></View>
        <Text style={styles.price}>{formatMoney(product.priceCents)}</Text>
        <Text style={styles.description}>{product.description}</Text>
        <View style={styles.statsRow}>
          <View style={styles.stat}><Text style={styles.statValue}>{product.quantityInStock}</Text><Text style={styles.statLabel}>Available</Text></View>
          <View style={styles.stat}><Text style={[styles.statValue, low && styles.warn]}>{product.lowStockThreshold}</Text><Text style={styles.statLabel}>Low threshold</Text></View>
        </View>
        <Text style={styles.sectionTitle}>Stock adjustment</Text>
        <View style={styles.actions}>
          <Pressable onPress={() => adjustStock(-1)} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.secondaryButton, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.secondaryText}>-1 unit</Text></Pressable>
          <Pressable onPress={() => adjustStock(1)} android_ripple={{ color: 'rgba(0,0,0,0.12)' }} style={({ pressed }) => [styles.primaryButton, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.primaryText}>+1 unit</Text></Pressable>
        </View>
        <Text style={styles.note}>Stock updates are persisted locally and low-stock status recalculates immediately.</Text>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  scroll: { flex: 1 },
  content: { padding: s(4), paddingBottom: s(8) },
  hero: { height: s(32), borderRadius: s(3), backgroundColor: colors.primaryLight, alignItems: 'center', justifyContent: 'center', marginBottom: s(4) },
  heroText: { fontFamily: 'Inter-Bold', fontSize: 36, lineHeight: 43, fontWeight: '700', letterSpacing: -0.5, color: colors.primaryDark },
  price: { fontFamily: 'Inter-Bold', fontSize: 26, lineHeight: 31, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  description: { marginTop: s(2), fontFamily: 'Inter-Regular', fontSize: 15, lineHeight: 21, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  statsRow: { flexDirection: 'row', marginTop: s(5) },
  stat: { flex: 1, minHeight: s(24), borderRadius: s(3), backgroundColor: colors.surface, borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, padding: s(3), marginRight: s(2) },
  statValue: { fontFamily: 'Inter-Bold', fontSize: 24, lineHeight: 29, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  statLabel: { marginTop: s(1), fontFamily: 'Inter-Regular', fontSize: 12, lineHeight: 17, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  warn: { color: colors.warning },
  sectionTitle: { marginTop: s(6), marginBottom: s(3), fontFamily: 'Inter-Bold', fontSize: 18, lineHeight: 22, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  actions: { flexDirection: 'row' },
  secondaryButton: { flex: 1, minHeight: s(12), borderRadius: s(2), backgroundColor: colors.surface, borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, alignItems: 'center', justifyContent: 'center', marginRight: s(2) },
  primaryButton: { flex: 1, minHeight: s(12), borderRadius: s(2), backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center' },
  secondaryText: { fontFamily: 'Inter-Bold', fontSize: 14, lineHeight: 20, fontWeight: '700', letterSpacing: 0.2, color: colors.textPrimary },
  primaryText: { fontFamily: 'Inter-Bold', fontSize: 14, lineHeight: 20, fontWeight: '700', letterSpacing: 0.2, color: colors.textInverse },
  note: { marginTop: s(4), fontFamily: 'Inter-Regular', fontSize: 13, lineHeight: 18, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  missing: { padding: s(4), fontFamily: 'Inter-SemiBold', fontSize: 16, lineHeight: 22, fontWeight: '600', letterSpacing: 0.2, color: colors.error },
  pressed: { opacity: 0.7 },
});
