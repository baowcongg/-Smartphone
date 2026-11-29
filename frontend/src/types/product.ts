export interface Product {
  id: number
  brand: string
  model: string
  ram_gb: number
  rom_gb: number
  color: string
  condition: 'new' | 'used'
  retail_price: number
  stock: number
  image_url: string
  category: 'phone' | 'tablet' | 'laptop' | 'audio' | 'accessory'
}
