import { Ionicons } from '@expo/vector-icons';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import React from 'react';
import { Platform, StyleSheet } from 'react-native';
import CheckoutScreen from '../screens/CheckoutScreen';
import DashboardScreen from '../screens/DashboardScreen';
import DiscountsScreen from '../screens/DiscountsScreen';
import LoginScreen from '../screens/LoginScreen';
import NotFoundScreen from '../screens/NotFoundScreen';
import OrderDetailScreen from '../screens/OrderDetailScreen';
import OrdersScreen from '../screens/OrdersScreen';
import ProductDetailScreen from '../screens/ProductDetailScreen';
import ProductFormScreen from '../screens/ProductFormScreen';
import ProductsScreen from '../screens/ProductsScreen';
import ReturnRequestScreen from '../screens/ReturnRequestScreen';
import ReturnsScreen from '../screens/ReturnsScreen';
import SignupScreen from '../screens/SignupScreen';
import { colors } from '../theme/colors';
import { s } from '../theme/spacing';

export type RootStackParamList = {
  Login: undefined;
  Signup: undefined;
  MainTabs: undefined;
  Dashboard: undefined;
  Products: undefined;
  ProductDetail: { id: string };
  ProductForm: { id?: string } | undefined;
  Orders: undefined;
  OrderDetail: { id: string };
  Checkout: undefined;
  Returns: undefined;
  ReturnRequest: { orderId: string };
  Discounts: undefined;
  NotFound: undefined;
};

export type MainTabParamList = {
  Dashboard: undefined;
  Products: undefined;
  Orders: undefined;
  Returns: undefined;
  Discounts: undefined;
};

const Stack = createNativeStackNavigator<RootStackParamList>();
const Tab = createBottomTabNavigator<MainTabParamList>();

function MainTabs() {
  return (
    <Tab.Navigator screenOptions={({ route }) => ({
      headerShown: false,
      tabBarStyle: styles.tabBar,
      tabBarActiveTintColor: colors.primary,
      tabBarInactiveTintColor: colors.textSecondary,
      tabBarLabelStyle: styles.tabLabel,
      tabBarIcon: ({ color, size }) => {
        const icons: Record<keyof MainTabParamList, keyof typeof Ionicons.glyphMap> = {
          Dashboard: 'stats-chart-outline',
          Products: 'cube-outline',
          Orders: 'receipt-outline',
          Returns: 'return-down-back-outline',
          Discounts: 'pricetag-outline',
        };
        return <Ionicons name={icons[route.name]} size={size} color={color} />;
      },
    })}>
      <Tab.Screen name="Dashboard" component={DashboardScreen} />
      <Tab.Screen name="Products" component={ProductsScreen} />
      <Tab.Screen name="Orders" component={OrdersScreen} />
      <Tab.Screen name="Returns" component={ReturnsScreen} />
      <Tab.Screen name="Discounts" component={DiscountsScreen} />
    </Tab.Navigator>
  );
}

export function RootNavigator() {
  return (
    <Stack.Navigator initialRouteName="Login" screenOptions={{
      headerShown: false,
      headerStyle: { backgroundColor: colors.surface, ...Platform.select({ android: { elevation: 4 }, ios: {}, default: {} }) },
      headerTitleStyle: { fontFamily: 'Inter-SemiBold', fontWeight: '600', fontSize: 17, color: colors.textPrimary },
      headerTintColor: colors.primary,
      headerBackTitleVisible: false,
      headerShadowVisible: true,
    }}>
      <Stack.Screen name="Login" component={LoginScreen} />
      <Stack.Screen name="Signup" component={SignupScreen} />
      <Stack.Screen name="MainTabs" component={MainTabs} />
      <Stack.Screen name="ProductDetail" component={ProductDetailScreen} />
      <Stack.Screen name="ProductForm" component={ProductFormScreen} />
      <Stack.Screen name="OrderDetail" component={OrderDetailScreen} />
      <Stack.Screen name="Checkout" component={CheckoutScreen} />
      <Stack.Screen name="ReturnRequest" component={ReturnRequestScreen} />
      <Stack.Screen name="NotFound" component={NotFoundScreen} />
    </Stack.Navigator>
  );
}

const styles = StyleSheet.create({
  tabBar: { backgroundColor: colors.surface, borderTopColor: colors.border, borderTopWidth: StyleSheet.hairlineWidth, height: Platform.select({ ios: s(21), android: s(15), default: s(15) }), paddingBottom: Platform.select({ ios: s(7), android: s(2), default: s(2) }), paddingTop: s(2), ...Platform.select({ android: { elevation: 8 }, ios: {}, default: {} }) },
  tabLabel: { fontSize: 11, lineHeight: 15, fontWeight: '500', fontFamily: 'Inter-Medium', letterSpacing: 0.2 },
});
