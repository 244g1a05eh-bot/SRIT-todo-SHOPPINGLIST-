export const categories = [
  'Groceries',
  'Vegetables',
  'Fruits',
  'Electronics',
  'Personal Care',
  'Household',
] as const

export type Category = (typeof categories)[number]

export type ShoppingItem = {
  id: string
  name: string
  quantity: number
  category: Category
  price: number
  purchased: boolean
}

export type ShoppingData = {
  items: ShoppingItem[]
  budget: number
}
