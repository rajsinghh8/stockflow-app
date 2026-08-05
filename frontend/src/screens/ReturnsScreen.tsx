import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import React, { useEffect, useState } from 'react';
import { FlatList, Platform, Pressable, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { HeaderBar } from '../components/HeaderBar';
import { getProducts, getReturns, saveProducts, saveReturns } from '../data/store';
import { RootStackParamList } from '../navigation';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';
import { ReturnRecord } from '../types';

interface ReturnsScreenProps { navigation: NativeStackNavigationProp<RootStackParamList, 'Returns'>; }

export default function ReturnsScreen({ navigation }: ReturnsScreenProps) {
  const [returns, setReturns] = useState<ReturnRecord[]>([]);
  useEffect(() => { getReturns().then(setReturns); }, []);
  const processReturn = async (record: ReturnRecord) => {
    if (record.status === 'Processed') return;
    const products = await getProducts();
    const nextProducts = products.map(product => {
      const returned = record.items.find(item => item.productId === product.id);
      return returned ? { ...product, quantityInStock: product.quantityInStock + returned.quantity } : product;
    });
    const nextReturns = returns.map(item => item.id === record.id ? { ...item, status: 'Processed' as const, restocked: true } : item);
    setReturns(nextReturns);
    await saveProducts(nextProducts);
    await saveReturns(nextReturns);
  };
  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <HeaderBar title="Returns" subtitle="Requests and restocking" />
      <FlatList style={styles.list} contentContainerStyle={styles.content} data={returns} keyExtractor={item => item.id} renderItem={({ item }) => <View style={styles.card}><View style={styles.cardTop}><View style={styles.info}><Text style={styles.title}>Return {item.id.toUpperCase()}</Text><Text style={styles.reason}>{item.reason}</Text><Text style={styles.reason}>Order {item.orderId.toUpperCase()} • {item.items.length} items</Text></View><Text style={[styles.status, item.status === 'Processed' && styles.done]}>{item.status}</Text></View><Pressable onPress={() => processReturn(item)} disabled={item.status === 'Processed'} android_ripple={{ color: 'rgba(0,0,0,0.08)' }} style={({ pressed }) => [styles.button, item.status === 'Processed' && styles.disabled, pressed && Platform.OS === 'ios' && styles.pressed]}><Text style={styles.buttonText}>Approve and restock</Text></Pressable></View>} ItemSeparatorComponent={() => <View style={styles.gap} />} showsVerticalScrollIndicator={false} removeClippedSubviews={Platform.OS === 'android'} initialNumToRender={10} maxToRenderPerBatch={10} windowSize={5} />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.background, ...(Platform.OS === 'web' ? { overflow: 'hidden' as const, maxHeight: '100vh' as any } : {}) },
  list: { flex: 1 },
  content: { padding: s(4), paddingBottom: s(8) },
  card: { padding: s(3), borderRadius: s(3), backgroundColor: colors.surface, borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, ...Platform.select({ ios: { shadowColor: colors.shadowColor, shadowOffset: { width: 0, height: s(1) }, shadowOpacity: 0.08, shadowRadius: s(2) }, android: { elevation: 4 }, default: {} }) },
  cardTop: { flexDirection: 'row', justifyContent: 'space-between' },
  info: { flex: 1, marginRight: s(3) },
  title: { fontFamily: 'Inter-Bold', fontSize: 16, lineHeight: 22, fontWeight: '700', letterSpacing: 0.2, color: colors.textPrimary },
  reason: { marginTop: s(1), fontFamily: 'Inter-Regular', fontSize: 13, lineHeight: 18, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
  status: { fontFamily: 'Inter-Bold', fontSize: 12, lineHeight: 17, fontWeight: '700', letterSpacing: 0.2, color: colors.warning },
  done: { color: colors.success },
  button: { marginTop: s(4), minHeight: s(11), borderRadius: s(2), backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center' },
  buttonText: { fontFamily: 'Inter-Bold', fontSize: 14, lineHeight: 20, fontWeight: '700', letterSpacing: 0.2, color: colors.textInverse },
  disabled: { backgroundColor: colors.textDisabled },
  gap: { height: s(3) },
  pressed: { opacity: 0.7 },
});
