import { DiscountCode, Order, Product, ReturnRecord, User } from '../types';

export const demoUsers: User[] = [
  { id: 'u1', name: 'Admin Morgan', email: 'admin@stockflow.test', password: 'password123', role: 'admin' },
  { id: 'u2', name: 'Staff Riley', email: 'staff@stockflow.test', password: 'password123', role: 'staff' },
  { id: 'u3', name: 'Customer Casey', email: 'customer@stockflow.test', password: 'password123', role: 'customer' },
];

export const products: Product[] = [
  { id: 'p1', name: 'Canvas Tote Bag', sku: 'BAG-CAN-001', description: 'Heavy cotton tote for daily shopping and in-store pickup orders.', priceCents: 2400, quantityInStock: 14, lowStockThreshold: 8, status: 'active' },
  { id: 'p2', name: 'Insulated Bottle', sku: 'BOT-INS-020', description: 'Stainless bottle with 24-hour cold retention.', priceCents: 3600, quantityInStock: 5, lowStockThreshold: 6, status: 'active' },
  { id: 'p3', name: 'Desk Organizer', sku: 'DSK-ORG-105', description: 'Compact bamboo organizer for stationery and small devices.', priceCents: 3100, quantityInStock: 18, lowStockThreshold: 7, status: 'active' },
  { id: 'p4', name: 'Wireless Label Scanner', sku: 'SCN-WIR-300', description: 'Bluetooth scanner for warehouse receiving and cycle counts.', priceCents: 12900, quantityInStock: 3, lowStockThreshold: 4, status: 'active' },
  { id: 'p5', name: 'Packing Tape 6-Pack', sku: 'PKG-TAP-006', description: 'Clear shipping tape for daily fulfillment.', priceCents: 1800, quantityInStock: 24, lowStockThreshold: 10, status: 'active' },
  { id: 'p6', name: 'Thermal Shipping Labels', sku: 'LBL-THM-500', description: 'Roll of 500 adhesive thermal labels.', priceCents: 2200, quantityInStock: 7, lowStockThreshold: 12, status: 'active' },
  { id: 'p7', name: 'Ceramic Mug', sku: 'MUG-CER-012', description: 'Matte ceramic mug in retail gift packaging.', priceCents: 1700, quantityInStock: 0, lowStockThreshold: 5, status: 'inactive' },
  { id: 'p8', name: 'Notebook Set', sku: 'NTE-SET-003', description: 'Three dot-grid notebooks for office and school use.', priceCents: 1500, quantityInStock: 32, lowStockThreshold: 9, status: 'active' },
  { id: 'p9', name: 'Reusable Mailer', sku: 'PKG-MAI-010', description: 'Durable reusable padded mailer for returns.', priceCents: 900, quantityInStock: 11, lowStockThreshold: 10, status: 'active' },
  { id: 'p10', name: 'Shelf Bin Large', sku: 'BIN-LRG-044', description: 'Large plastic bin for warehouse shelf organization.', priceCents: 2800, quantityInStock: 4, lowStockThreshold: 5, status: 'active' },
];

export const discounts: DiscountCode[] = [
  { id: 'd1', code: 'WELCOME10', type: 'percentage', value: 10, expirationDate: '2027-12-31', usageLimit: 200, timesUsed: 48, active: true },
  { id: 'd2', code: 'SHIP5', type: 'fixed', value: 500, expirationDate: '2027-08-31', usageLimit: 150, timesUsed: 22, active: true },
  { id: 'd3', code: 'SPRING20', type: 'percentage', value: 20, expirationDate: '2026-04-30', usageLimit: 100, timesUsed: 100, active: false },
  { id: 'd4', code: 'PICKUP8', type: 'percentage', value: 8, expirationDate: '2027-10-15', usageLimit: 80, timesUsed: 11, active: true },
];

export const orders: Order[] = [
  { id: 'o1', customerId: 'u3', customerName: 'Customer Casey', discountCode: 'WELCOME10', discountCents: 600, status: 'Delivered', shippingAddress: '14 Market Street, Austin, TX', createdAt: '2026-07-12T10:00:00Z', updatedAt: '2026-07-18T15:40:00Z', lineItems: [{ id: 'li1', productId: 'p1', productName: 'Canvas Tote Bag', sku: 'BAG-CAN-001', quantity: 2, priceCents: 2400 }, { id: 'li2', productId: 'p9', productName: 'Reusable Mailer', sku: 'PKG-MAI-010', quantity: 2, priceCents: 900 }] },
  { id: 'o2', customerId: 'u3', customerName: 'Customer Casey', discountCents: 0, status: 'Paid', shippingAddress: '14 Market Street, Austin, TX', createdAt: '2026-07-23T09:30:00Z', updatedAt: '2026-07-23T09:35:00Z', lineItems: [{ id: 'li3', productId: 'p2', productName: 'Insulated Bottle', sku: 'BOT-INS-020', quantity: 1, priceCents: 3600 }, { id: 'li4', productId: 'p8', productName: 'Notebook Set', sku: 'NTE-SET-003', quantity: 3, priceCents: 1500 }] },
  { id: 'o3', customerId: 'u4', customerName: 'Jamie Lee', discountCode: 'SHIP5', discountCents: 500, status: 'Shipped', shippingAddress: '88 Pine Avenue, Denver, CO', createdAt: '2026-07-20T14:20:00Z', updatedAt: '2026-07-24T12:15:00Z', lineItems: [{ id: 'li5', productId: 'p5', productName: 'Packing Tape 6-Pack', sku: 'PKG-TAP-006', quantity: 4, priceCents: 1800 }] },
  { id: 'o4', customerId: 'u5', customerName: 'Taylor Green', discountCents: 0, status: 'Fulfilled', shippingAddress: '200 Cedar Road, Boise, ID', createdAt: '2026-07-22T11:45:00Z', updatedAt: '2026-07-25T08:15:00Z', lineItems: [{ id: 'li6', productId: 'p4', productName: 'Wireless Label Scanner', sku: 'SCN-WIR-300', quantity: 1, priceCents: 12900 }] },
  { id: 'o5', customerId: 'u6', customerName: 'Robin Patel', discountCents: 0, status: 'Pending', shippingAddress: '61 Lake View, Madison, WI', createdAt: '2026-07-27T16:10:00Z', updatedAt: '2026-07-27T16:10:00Z', lineItems: [{ id: 'li7', productId: 'p3', productName: 'Desk Organizer', sku: 'DSK-ORG-105', quantity: 2, priceCents: 3100 }] },
];

export const returns: ReturnRecord[] = [
  { id: 'r1', orderId: 'o1', customerId: 'u3', reason: 'Changed mind on one mailer', status: 'Requested', restocked: false, createdAt: '2026-07-24T10:00:00Z', items: [{ lineItemId: 'li2', productId: 'p9', productName: 'Reusable Mailer', quantity: 1 }] },
  { id: 'r2', orderId: 'o1', customerId: 'u3', reason: 'Tote bag color mismatch', status: 'Processed', restocked: true, createdAt: '2026-07-22T14:00:00Z', items: [{ lineItemId: 'li1', productId: 'p1', productName: 'Canvas Tote Bag', quantity: 1 }] },
];
