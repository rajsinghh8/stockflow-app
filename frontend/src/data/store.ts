import { apiClient } from '../api/client';
import { DiscountCode, Order, Product, ReturnRecord, Session, User } from '../types';
import { storage } from '../utils/storage';
import { demoUsers, discounts, orders, products, returns } from './mockData';

export const USE_MOCK = true;

const keys = {
  users: 'stockflow_users',
  products: 'stockflow_products',
  orders: 'stockflow_orders',
  returns: 'stockflow_returns',
  discounts: 'stockflow_discounts',
};

async function readJson<T>(key: string, fallback: T): Promise<T> {
  const raw = await storage.getItem(key);
  if (!raw) {
    await storage.setItem(key, JSON.stringify(fallback));
    return fallback;
  }
  return JSON.parse(raw) as T;
}

async function writeJson<T>(key: string, value: T): Promise<T> {
  await storage.setItem(key, JSON.stringify(value));
  return value;
}

async function localLogin(email: string, password: string): Promise<Session | null> {
  const saved = await readJson<User[]>(keys.users, []);
  const match = [...demoUsers, ...saved].find(u => u.email.toLowerCase() === email.toLowerCase() && u.password === password);
  if (!match) return null;
  return { token: `mock-${match.id}`, userId: match.id, name: match.name, email: match.email, role: match.role };
}

export async function login(email: string, password: string): Promise<Session | null> {
  const session = USE_MOCK ? await localLogin(email, password) : (await apiClient.post('/api/v1/auth/login', { email, password })).data;
  if (!session) return null;
  await storage.setItem('auth_token', JSON.stringify(session));
  return session;
}

async function localSignup(name: string, email: string, password: string): Promise<Session | null> {
  const saved = await readJson<User[]>(keys.users, []);
  const exists = [...demoUsers, ...saved].some(u => u.email.toLowerCase() === email.toLowerCase());
  if (exists) return null;
  const user: User = { id: `u${Date.now()}`, name, email, password, role: 'customer' };
  await writeJson(keys.users, [...saved, user]);
  return { token: `mock-${user.id}`, userId: user.id, name: user.name, email: user.email, role: user.role };
}

export async function signup(name: string, email: string, password: string): Promise<Session | null> {
  const session = USE_MOCK ? await localSignup(name, email, password) : (await apiClient.post('/api/v1/auth/signup', { name, email, password })).data;
  if (!session) return null;
  await storage.setItem('auth_token', JSON.stringify(session));
  return session;
}

export async function logout(): Promise<void> {
  await storage.deleteItem('auth_token');
}

async function localGetProducts(): Promise<Product[]> {
  return readJson<Product[]>(keys.products, products);
}

export async function getProducts(): Promise<Product[]> {
  if (USE_MOCK) return localGetProducts();
  const res = await apiClient.get('/api/v1/products');
  return res.data;
}

export async function saveProducts(next: Product[]): Promise<Product[]> {
  if (USE_MOCK) return writeJson(keys.products, next);
  const res = await apiClient.put('/api/v1/products/bulk', next);
  return res.data;
}

export async function createProduct(input: Omit<Product, 'id'>): Promise<Product> {
  if (USE_MOCK) {
    const all = await localGetProducts();
    const created: Product = { ...input, id: `p${Date.now()}` };
    await writeJson(keys.products, [created, ...all]);
    return created;
  }
  const res = await apiClient.post('/api/v1/products', input);
  return res.data;
}

export async function updateProduct(id: string, changes: Partial<Product>): Promise<Product | null> {
  if (USE_MOCK) {
    const all = await localGetProducts();
    let updated: Product | null = null;
    const next = all.map(item => {
      if (item.id !== id) return item;
      updated = { ...item, ...changes };
      return updated;
    });
    await writeJson(keys.products, next);
    return updated;
  }
  const res = await apiClient.patch(`/api/v1/products/${id}`, changes);
  return res.data;
}

async function localGetOrders(): Promise<Order[]> {
  return readJson<Order[]>(keys.orders, orders);
}

export async function getOrders(): Promise<Order[]> {
  if (USE_MOCK) return localGetOrders();
  const res = await apiClient.get('/api/v1/orders');
  return res.data;
}

export async function saveOrders(next: Order[]): Promise<Order[]> {
  if (USE_MOCK) return writeJson(keys.orders, next);
  const res = await apiClient.put('/api/v1/orders/bulk', next);
  return res.data;
}

async function localGetReturns(): Promise<ReturnRecord[]> {
  return readJson<ReturnRecord[]>(keys.returns, returns);
}

export async function getReturns(): Promise<ReturnRecord[]> {
  if (USE_MOCK) return localGetReturns();
  const res = await apiClient.get('/api/v1/returns');
  return res.data;
}

export async function saveReturns(next: ReturnRecord[]): Promise<ReturnRecord[]> {
  if (USE_MOCK) return writeJson(keys.returns, next);
  const res = await apiClient.put('/api/v1/returns/bulk', next);
  return res.data;
}

export async function createReturn(input: Omit<ReturnRecord, 'id' | 'createdAt' | 'status' | 'restocked'>): Promise<ReturnRecord> {
  if (USE_MOCK) {
    const all = await localGetReturns();
    const created: ReturnRecord = { ...input, id: `r${Date.now()}`, createdAt: new Date().toISOString(), status: 'Requested', restocked: false };
    await writeJson(keys.returns, [created, ...all]);
    return created;
  }
  const res = await apiClient.post('/api/v1/returns', input);
  return res.data;
}

export async function getDiscounts(): Promise<DiscountCode[]> {
  if (USE_MOCK) return readJson<DiscountCode[]>(keys.discounts, discounts);
  const res = await apiClient.get('/api/v1/discounts');
  return res.data;
}

export async function saveDiscounts(next: DiscountCode[]): Promise<DiscountCode[]> {
  if (USE_MOCK) return writeJson(keys.discounts, next);
  const res = await apiClient.put('/api/v1/discounts/bulk', next);
  return res.data;
}

export async function createDiscount(input: Omit<DiscountCode, 'id' | 'timesUsed'>): Promise<DiscountCode> {
  if (USE_MOCK) {
    const all = await getDiscounts();
    const created: DiscountCode = { ...input, id: `d${Date.now()}`, timesUsed: 0 };
    await saveDiscounts([created, ...all]);
    return created;
  }
  const res = await apiClient.post('/api/v1/discounts', input);
  return res.data;
}
