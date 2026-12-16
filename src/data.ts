import type { ShoppingData } from './types'

export const initialData: ShoppingData = {
  budget: 240,
  items: [
    { id: 'milk', name: 'Oat milk', quantity: 2, category: 'Groceries', price: 4.5, purchased: true },
    { id: 'avocado', name: 'Avocados', quantity: 4, category: 'Fruits', price: 1.75, purchased: true },
    { id: 'spinach', name: 'Baby spinach', quantity: 1, category: 'Vegetables', price: 3.49, purchased: false },
    { id: 'coffee', name: 'Whole bean coffee', quantity: 1, category: 'Groceries', price: 14.99, purchased: false },
    { id: 'dish-soap', name: 'Dish soap', quantity: 1, category: 'Household', price: 5.25, purchased: false },
    { id: 'shampoo', name: 'Daily shampoo', quantity: 1, category: 'Personal Care', price: 8.99, purchased: false },
  ],
}
