import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { RouteProp } from '@react-navigation/native';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect, useState } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, ScrollView, StyleSheet, Text, TextInput } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HeaderBar } from '../components/HeaderBar';
import { createProduct, getProducts, updateProduct } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';

interface ProductFormScreenProps {
  navigation: NativeStackNavigationProp<RootStackParamList, 'ProductForm'>;
  route: RouteProp<RootStackParamList, 'ProductForm'>;
}

export default function ProductFormScreen({ navigation, route }: ProductFormScreenProps) {
  const editingId = route.params?.id;
  const [name, setName] = useState('');
  const [sku, setSku] = useState('');
  const [description, setDescription] = useState('');
  const [price, setPrice] = useState('');
  const [stock, setStock] = useState('');
  const [threshold, setThreshold] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    if (!editingId) return;
    getProducts().then(all => {
      const product = all.find(item => item.id === editingId);
      if (!product) return;
      setName(product.name);
      setSku(product.sku);
      setDescription(product.description);
      setPrice((product.priceCents / 100).toFixed(2));
      setStock(String(product.quantityInStock));
      setThreshold(String(product.lowStockThreshold));
    });
  }, [editingId]);

  const submit = async () => {
    setError('');
    const priceCents = Math.round(Number(price) * 100);
    const quantityInStock = Number(stock);
    const lowStockThreshold = Number(threshold);
    if (!name.trim() || !sku.trim() || !description.trim() || !Number.isFinite(priceCents) || !Number.isFinite(quantityInStock) || !Number.isFinite(lowStockThreshold)) {
      setError('Enter complete product details');
      return;
    }
    if (editingId) {
      await updateProduct(editingId, { name, sku, description, priceCents, quantityInStock, lowStockThreshold });
    } else {
      await createProduct({ name, sku, description, priceCents, quantityInStock, lowStockThreshold, status: 'active' });
    }
    navigation.goBack();
  };

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <HeaderBar title={editingId ? 'Edit product' : 'New product'} onBack={() => navigation.goBack()} />
      <KeyboardAvoidingView style={styles.keyboard} behavior={Platform.OS === 'ios' ? 'padding' : 'height'} keyboardVerticalOffset={Platform.OS === 'ios' ? 0 : s(5)}>
        <ScrollView style={styles.scroll} contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
          <Text style={styles.label}>Name</Text><TextInput style={styles.input} value={name} onChangeText={setName} placeholder="Product name" placeholderTextColor={colors.textDisabled} autoCapitalize="words" autoCorrect={false} returnKeyType="next" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          <Text style={styles.label}>SKU</Text><TextInput style={styles.input} value={sku} onChangeText={setSku} placeholder="SKU-001" placeholderTextColor={colors.textDisabled} autoCapitalize="characters" autoCorrect={false} returnKeyType="next" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          <Text style={styles.label}>Description</Text><TextInput style={[styles.input, styles.textArea]} value={description} onChangeText={setDescription} placeholder="Description" placeholderTextColor={colors.textDisabled} autoCapitalize="sentences" autoCorrect={false} multiline returnKeyType="done" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          <Text style={styles.label}>Price</Text><TextInput style={styles.input} value={price} onChangeText={setPrice} placeholder="24.00" placeholderTextColor={colors.textDisabled} keyboardType="decimal-pad" autoCapitalize="none" autoCorrect={false} returnKeyType="next" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          <Text style={styles.label}>Stock quantity</Text><TextInput style={styles.input} value={stock} onChangeText={setStock} placeholder="10" placeholderTextColor={colors.textDisabled} keyboardType="number-pad" autoCapitalize="none" autoCorrect={false} returnKeyType="next" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          <Text style={styles.label}>Low-stock threshold</Text><TextInput style={styles.input} value={threshold} onChangeText={setThreshold} placeholder="5" placeholderTextColor={colors.textDisabled} keyboardType="number-pad" autoCapitalize="none" autoCorrect={false} returnKeyType="done" underlineColorAndroid="transparent" selectionColor={colors.primary} />
          {error ? <Text style={styles.error}>{error}</Text> : null}
          <Pressable onPress={submit} android_ripple={{ color: 'rgba(0,0,0,0.12)' }} style={({ pressed }) => [styles.button, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.buttonText}>Save product</Text></Pressable>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  keyboard: { flex: 1 },
  scroll: { flex: 1 },
  content: { padding: s(4), paddingBottom: s(8) },
  label: { marginTop: s(3), marginBottom: s(2), fontFamily: 'Inter-SemiBold', fontSize: 13, lineHeight: 18, fontWeight: '600', letterSpacing: 0.2, color: colors.textPrimary },
  input: { minHeight: s(12), borderRadius: s(2), borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, backgroundColor: colors.surface, paddingHorizontal: s(3), fontFamily: 'Inter-Regular', fontSize: 15, lineHeight: 21, fontWeight: '400', letterSpacing: 0.2, color: colors.textPrimary },
  textArea: { minHeight: s(24), paddingTop: s(3), textAlignVertical: 'top' },
  error: { marginTop: s(3), fontFamily: 'Inter-SemiBold', fontSize: 13, lineHeight: 18, fontWeight: '600', letterSpacing: 0.2, color: colors.error },
  button: { marginTop: s(6), minHeight: s(12), borderRadius: s(2), backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center' },
  buttonText: { fontFamily: 'Inter-Bold', fontSize: 15, lineHeight: 21, fontWeight: '700', letterSpacing: 0.2, color: colors.textInverse },
  pressed: { opacity: 0.7 },
});
