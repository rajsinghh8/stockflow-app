import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect, useMemo, useState } from 'react';
import { FlatList, Platform, Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HeaderBar } from '../components/HeaderBar';
import { ProductCard } from '../components/ProductCard';
import { getProducts, saveProducts } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { Product } from '../types';

interface ProductsScreenProps {
  navigation: NativeStackNavigationProp<RootStackParamList, 'Products'>;
}

export default function ProductsScreen({ navigation }: ProductsScreenProps) {
  const [items, setItems] = useState<Product[]>([]);
  const [query, setQuery] = useState('');
  const [filter, setFilter] = useState<'all' | 'low' | 'active'>('all');

  useEffect(() => { getProducts().then(setItems); }, []);

  const rendered = useMemo(() => items.filter(item => {
    const matchesQuery = `${item.name} ${item.sku}`.toLowerCase().includes(query.toLowerCase());
    const matchesFilter = filter === 'all' || (filter === 'low' && item.quantityInStock <= item.lowStockThreshold) || (filter === 'active' && item.status === 'active');
    return matchesQuery && matchesFilter;
  }), [items, query, filter]);

  const toggleProduct = async (product: Product) => {
    const next = items.map(item => item.id === product.id ? { ...item, status: item.status === 'active' ? 'inactive' as const : 'active' as const } : item);
    setItems(next);
    await saveProducts(next);
  };

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <HeaderBar title="Products" subtitle="Catalog and stock levels" actionLabel="Add" onAction={() => navigation.navigate('ProductForm', {})} />
      <View style={styles.toolbar}>
        <TextInput style={styles.search} value={query} onChangeText={setQuery} placeholder="Search products or SKU" placeholderTextColor={colors.textDisabled} autoCapitalize="none" autoCorrect={false} returnKeyType="search" underlineColorAndroid="transparent" selectionColor={colors.primary} />
        <View style={styles.chips}>
          {(['all', 'active', 'low'] as const).map(option => <Pressable key={option} onPress={() => setFilter(option)} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.chip, filter === option && styles.chipActive, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={[styles.chipText, filter === option && styles.chipTextActive]}>{option.toUpperCase()}</Text></Pressable>)}
        </View>
        <Text style={styles.hint}>Tip: tap ••• on a product to activate or deactivate it.</Text>
      </View>
      <FlatList style={styles.list} contentContainerStyle={styles.listContent} data={rendered} keyExtractor={item => item.id} renderItem={({ item }) => <ProductCard product={item} onPress={() => navigation.navigate('ProductDetail', { id: item.id })} onMenu={() => toggleProduct(item)} />} ItemSeparatorComponent={() => <View style={styles.gap} />} showsVerticalScrollIndicator={false} removeClippedSubviews={Platform.OS === 'android'} initialNumToRender={10} maxToRenderPerBatch={10} windowSize={5} />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  toolbar: { padding: s(4), backgroundColor: colors.background },
  search: { minHeight: s(12), borderRadius: s(2), borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, backgroundColor: colors.surface, paddingHorizontal: s(3), fontFamily: 'Inter-Regular', fontSize: 15, lineHeight: 21, fontWeight: '400', letterSpacing: 0.2, color: colors.textPrimary },
  chips: { flexDirection: 'row', marginTop: s(3) },
  chip: { minHeight: s(9), paddingHorizontal: s(3), borderRadius: s(5), borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, alignItems: 'center', justifyContent: 'center', marginRight: s(2), backgroundColor: colors.surface },
  chipActive: { backgroundColor: colors.primaryLight, borderColor: colors.primary },
  chipText: { fontFamily: 'Inter-Bold', fontSize: 11, lineHeight: 15, fontWeight: '700', letterSpacing: 1.2, color: colors.textSecondary },
  chipTextActive: { color: colors.primaryDark },
  hint: { marginTop: s(2), fontFamily: 'Inter-Regular', fontSize: 12, lineHeight: 17, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  list: { flex: 1 },
  listContent: { paddingHorizontal: s(4), paddingBottom: s(8) },
  gap: { height: s(3) },
  pressed: { opacity: 0.7 },
});
