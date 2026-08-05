# Stockflow frontend — Screens & Navigation

## How to run
cd /home/hewlett/projects/frontendX_backend_merged/frontend_runs/run_4736f62f_20260728_085735/project
npm install && npx expo start
# Press 'a' for Android, 'i' for iOS simulator, 'w' for web,
# or scan the QR code with the Expo Go app on a physical iOS/Android device.

## Screens
| Screen | File | Description |
|--------|------|-------------|
| Login | src/screens/LoginScreen.tsx | Mock client-side authentication for admin, staff, or customer demo users. |
| Signup | src/screens/SignupScreen.tsx | Customer account creation with validation and persisted mock session. |
| Dashboard | src/screens/DashboardScreen.tsx | Admin/staff sales metrics, open order count, best sellers, and low-stock summary. |
| Products | src/screens/ProductsScreen.tsx | Product catalog list with search, active/low-stock filters, and deactivate toggle. |
| ProductDetail | src/screens/ProductDetailScreen.tsx | Product detail view with stock level, threshold, edit navigation, and live stock adjustment. |
| ProductForm | src/screens/ProductFormScreen.tsx | Create or edit product fields, persisted through the mock store. |
| Orders | src/screens/OrdersScreen.tsx | Paginated order pipeline with status filters and lifecycle advancement. |
| OrderDetail | src/screens/OrderDetailScreen.tsx | Order line items, totals, cancellation before fulfillment, stock restore, and return request CTA. |
| Checkout | src/screens/CheckoutScreen.tsx | Mock paid checkout with quantity controls, discount validation, oversell prevention, and stock decrement. |
| Returns | src/screens/ReturnsScreen.tsx | Return request list with approval/restocking actions. |
| ReturnRequest | src/screens/ReturnRequestScreen.tsx | Return request form for delivered orders with quantity validation. |
| Discounts | src/screens/DiscountsScreen.tsx | Discount code list with active toggles and quick code creation. |
| NotFound | src/screens/NotFoundScreen.tsx | Fallback screen with a back action. |

## Navigation map
- Login -> MainTabs (submit valid credentials via `login()`).
- Login -> Signup (tap create customer account).
- Signup -> MainTabs (submit valid signup via `signup()`).
- Dashboard -> Login (tap Logout, calls `logout()`).
- Products -> ProductForm (tap Add).
- Products -> ProductDetail (tap product card body).
- Products -> Products (tap product card kebab to toggle active/inactive status).
- ProductDetail -> Products (tap back).
- ProductDetail -> ProductForm (tap Edit).
- ProductDetail -> ProductDetail (tap +1/-1 stock adjustment, persists stock).
- ProductForm -> previous screen (tap Save product after create/edit persistence).
- Orders -> Checkout (tap New).
- Orders -> OrderDetail (tap order card body).
- Orders -> Orders (tap order card kebab to advance lifecycle status).
- Checkout -> OrderDetail (tap Place paid order after stock and discount validation).
- OrderDetail -> ReturnRequest (tap Request return on delivered orders).
- OrderDetail -> OrderDetail (tap Cancel and restore stock for Pending/Paid orders).
- ReturnRequest -> Returns (submit valid return request).
- Returns -> Returns (tap Approve and restock to process a return and increase stock).
- Discounts -> Discounts (tap Add to create a code; tap status chip to toggle active). 

## Shared components
- src/components/HeaderBar.tsx — Reusable title/subtitle header with optional back chevron and right action button.
- src/components/MetricCard.tsx — Dashboard metric card with an icon, value, label, and semantic tone.
- src/components/ProductCard.tsx — Product list card using absolute-fill primary tap and separate kebab action.
- src/components/OrderCard.tsx — Order list card using absolute-fill primary tap and separate kebab action, with status and total.

## Design tokens
- primary: #2563EB
- primaryDark: #1E40AF
- primaryLight: #DBEAFE
- accent: #F97316
- background: #F8FAFC
- surface: #FFFFFF
- card: #FFFFFF
- border: #E2E8F0
- textPrimary: #0F172A
- textSecondary: #64748B
- textDisabled: #94A3B8
- textInverse: #FFFFFF
- success: #16A34A
- warning: #D97706
- error: #DC2626
- info: #0284C7
- shadowColor: #000000
