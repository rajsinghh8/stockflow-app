import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Platform, StyleSheet, Text, View } from 'react-native';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';

interface MetricCardProps {
  label: string;
  value: string;
  icon: keyof typeof Ionicons.glyphMap;
  tone: 'primary' | 'success' | 'warning' | 'info';
}

const toneColors = {
  primary: colors.primary,
  success: colors.success,
  warning: colors.warning,
  info: colors.info,
};

export function MetricCard({ label, value, icon, tone }: MetricCardProps) {
  return (
    <View style={styles.card}>
      <View style={[styles.iconWrap, { backgroundColor: tone === 'primary' ? colors.primaryLight : colors.background }]}>
        <Ionicons name={icon} size={s(5)} color={toneColors[tone]} />
      </View>
      <Text style={styles.value}>{value}</Text>
      <Text style={styles.label}>{label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  card: { flex: 1, minHeight: s(28), padding: s(3), borderRadius: s(3), backgroundColor: colors.card, borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, ...Platform.select({ ios: { shadowColor: colors.shadowColor, shadowOffset: { width: 0, height: s(1) }, shadowOpacity: 0.08, shadowRadius: s(2) }, android: { elevation: 4 }, default: {} }) },
  iconWrap: { width: s(9), height: s(9), borderRadius: s(2), alignItems: 'center', justifyContent: 'center', marginBottom: s(3) },
  value: { fontFamily: 'Inter-Bold', fontSize: 22, lineHeight: 26, fontWeight: '700', letterSpacing: -0.5, color: colors.textPrimary },
  label: { marginTop: s(1), fontFamily: 'Inter-Regular', fontSize: 12, lineHeight: 17, fontWeight: '400', letterSpacing: 0.2, color: colors.textSecondary },
});
