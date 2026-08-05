export type UserRole = 'customer' | 'staff' | 'admin';
export type ProductStatus = 'active' | 'inactive';
export type DiscountType = 'percentage' | 'fixed';
export type OrderStatus = 'Pending' | 'Paid' | 'Fulfilled' | 'Shipped' | 'Delivered' | 'Cancelled' | 'Returned';
export type ReturnStatus = 'Requested' | 'Approved' | 'Processed' | 'Rejected';

export interface User {
  id: string;
  name: string;
  email: string;
  password: string;
  role: UserRole;
}

export interface Session {
  token: string;
  userId: string;
  name: string;
  email: string;
  role: UserRole;
}

export interface Product {
  id: string;
  name: string;
  sku: string;
  description: string;
  priceCents: number;
  quantityInStock: number;
  lowStockThreshold: number;
  status: ProductStatus;
}

export interface DiscountCode {
  id: string;
  code: string;
  type: DiscountType;
  value: number;
  expirationDate: string;
  usageLimit: number;
  timesUsed: number;
  active: boolean;
}

export interface OrderLineItem {
  id: string;
  productId: string;
  productName: string;
  sku: string;
  quantity: number;
  priceCents: number;
}

export interface Order {
  id: string;
  customerId: string;
  customerName: string;
  lineItems: OrderLineItem[];
  discountCode?: string;
  discountCents: number;
  status: OrderStatus;
  shippingAddress: string;
  createdAt: string;
  updatedAt: string;
}

export interface ReturnRecord {
  id: string;
  orderId: string;
  customerId: string;
  items: Array<{ lineItemId: string; productId: string; productName: string; quantity: number }>;
  reason: string;
  status: ReturnStatus;
  restocked: boolean;
  createdAt: string;
}

export interface DashboardMetric {
  id: string;
  label: string;
  value: string;
  tone: 'primary' | 'success' | 'warning' | 'info';
}
