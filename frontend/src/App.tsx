import { Route, Routes } from 'react-router-dom'
import BackToTopButton from './components/back-to-top-button'
import ChatWidget from './components/chat/chat-widget'
import ScrollToHash from './components/scroll-to-hash'
import ToastHost from './components/toast-host'
import AdminLoginsPage from './pages/admin-logins-page'
import AuthPage from './pages/auth-page'
import MyOrdersPage from './pages/my-orders-page'
import OrderLookupPage from './pages/order-lookup-page'
import CartPage from './pages/cart-page'
import CategoryPage from './pages/category-page'
import CheckoutPage from './pages/checkout-page'
import HomePage from './pages/home-page'
import ProductDetailPage from './pages/product-detail-page'
import InfoPage from './pages/info-page'
import SearchPage from './pages/search-page'

export default function App() {
  return (
    <>
      <ScrollToHash />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/san-pham/:id" element={<ProductDetailPage />} />
        <Route path="/tim-kiem" element={<SearchPage />} />
        <Route path="/gio-hang" element={<CartPage />} />
        <Route path="/thanh-toan" element={<CheckoutPage />} />
        <Route path="/don-hang-cua-toi" element={<MyOrdersPage />} />
        <Route path="/tra-cuu-don-hang" element={<OrderLookupPage />} />
        <Route path="/quan-tri/dang-nhap" element={<AdminLoginsPage />} />
        <Route path="/dang-nhap" element={<AuthPage mode="login" />} />
        <Route path="/dang-ky" element={<AuthPage mode="register" />} />
        <Route path="/ho-tro/:slug" element={<InfoPage />} />
        <Route path="/:slug" element={<CategoryPage />} />
      </Routes>
      <BackToTopButton />
      <ToastHost />
      <ChatWidget />
    </>
  )
}
