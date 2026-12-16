import { useEffect, useState } from 'react'
import { initialData } from '../data'
import { categories, type ShoppingData, type ShoppingItem } from '../types'

const STORAGE_KEY = 'smartcart-shopping-data'

function readStoredData(): ShoppingData {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (!stored) return initialData

    const parsed: unknown = JSON.parse(stored)
    if (typeof parsed === 'object' && parsed !== null && 'items' in parsed && 'budget' in parsed) {
      const candidate = parsed as { items: unknown; budget: unknown }
      if (
        Array.isArray(candidate.items) &&
        candidate.items.every(isShoppingItem) &&
        typeof candidate.budget === 'number' &&
        Number.isFinite(candidate.budget) &&
        candidate.budget > 0
      ) {
        return { items: candidate.items, budget: candidate.budget }
      }
    }
  } catch (error) {
    console.error('Unable to read SmartCart data from localStorage.', error)
  }
  return initialData
}

function isShoppingItem(value: unknown): value is ShoppingItem {
  if (typeof value !== 'object' || value === null) return false
  const item = value as Record<string, unknown>
  return (
    typeof item.id === 'string' &&
    typeof item.name === 'string' &&
    item.name.trim().length > 0 &&
    typeof item.quantity === 'number' &&
    Number.isInteger(item.quantity) &&
    item.quantity > 0 &&
    typeof item.price === 'number' &&
    Number.isFinite(item.price) &&
    item.price >= 0 &&
    typeof item.purchased === 'boolean' &&
    typeof item.category === 'string' &&
    categories.some((category) => category === item.category)
  )
}

export function useShoppingData() {
  const [data, setData] = useState<ShoppingData>(readStoredData)

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data))
    } catch (error) {
      console.error('Unable to save SmartCart data to localStorage.', error)
    }
  }, [data])

  return [data, setData] as const
}
