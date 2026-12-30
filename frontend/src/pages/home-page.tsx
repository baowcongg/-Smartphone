import { Link } from 'react-router-dom'
import BrandBar from '../components/brand-bar'
import CategorySidebar from '../components/category-sidebar'
import HeroBanner from '../components/hero-banner'
import ProductSection from '../components/product-section'
import QuickLinks from '../components/quick-links'
import SiteLayout from '../components/site-layout'
import { ANCHOR } from '../section-anchors'

export default function HomePage() {
  return (
    <SiteLayout>
      <div className="flex gap-3">
        <CategorySidebar />
        <HeroBanner />
      </div>
      <QuickLinks />
      {/* Source image has white padding above and below; the fixed ratio + cover crops it away. */}
      <Link to="/khuyen-mai" className="block overflow-hidden rounded-xl shadow-sm">
        <img src="/ads/banner.png" alt="Điện thoại giá tốt mỗi ngày - Thu cũ đổi mới, trợ giá đến 3 triệu" className="aspect-[6/1] w-full object-cover" />
      </Link>
      <ProductSection id={ANCHOR.deal} title="Deal sốc mỗi ngày" chips={['Hot trend', 'Hàng mới về']} viewAllTo="/khuyen-mai" />
      <BrandBar />
      <ProductSection id={ANCHOR.apple} title="Điện thoại Apple" chips={[]} brand="Apple" limit={20} newestFirst viewAllTo="/tim-kiem?q=Apple&category=phone" />
      <ProductSection id={ANCHOR.samsung} title="Điện thoại Samsung" chips={[]} brand="Samsung" viewAllTo="/tim-kiem?q=Samsung&category=phone" />
      <ProductSection id={ANCHOR.oppo} title="Điện thoại OPPO" chips={[]} brand="OPPO" viewAllTo="/tim-kiem?q=OPPO&category=phone" />
    </SiteLayout>
  )
}
