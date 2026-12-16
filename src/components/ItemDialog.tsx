import { useEffect, useState, type FormEvent } from 'react'
import { X } from 'lucide-react'
import { categories, type Category, type ShoppingItem } from '../types'

type ItemDialogProps = {
  item?: ShoppingItem
  onClose: () => void
  onSave: (item: Omit<ShoppingItem, 'id' | 'purchased'>) => void
}

export function ItemDialog({ item, onClose, onSave }: ItemDialogProps) {
  const [name, setName] = useState(item?.name ?? '')
  const [quantity, setQuantity] = useState(item?.quantity ?? 1)
  const [category, setCategory] = useState<Category>(item?.category ?? 'Groceries')
  const [price, setPrice] = useState(item?.price ?? 0)

  useEffect(() => {
    function onKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [onClose])

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    onSave({ name: name.trim(), quantity, category, price })
  }

  return (
    <div className="dialog-backdrop" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <section className="dialog" role="dialog" aria-modal="true" aria-labelledby="item-dialog-title">
        <div className="dialog-heading">
          <div>
            <span className="eyebrow">{item ? 'UPDATE YOUR LIST' : 'MAKE A SMARTER LIST'}</span>
            <h2 id="item-dialog-title">{item ? 'Edit item' : 'Add an item'}</h2>
          </div>
          <button className="icon-button" onClick={onClose} aria-label="Close dialog"><X size={19} /></button>
        </div>
        <form onSubmit={submit}>
          <label className="field-label" htmlFor="item-name">Product name</label>
          <input id="item-name" autoFocus required maxLength={70} placeholder="e.g. Almond butter" value={name} onChange={(event) => setName(event.target.value)} />
          <div className="form-grid">
            <div>
              <label className="field-label" htmlFor="item-quantity">Quantity</label>
              <input id="item-quantity" type="number" min="1" max="999" step="1" required value={quantity} onChange={(event) => setQuantity(Number(event.target.value))} />
            </div>
            <div>
              <label className="field-label" htmlFor="item-price">Price per item</label>
              <div className="input-prefix"><span>$</span><input id="item-price" type="number" min="0" max="100000" step="0.01" required value={price} onChange={(event) => setPrice(Number(event.target.value))} /></div>
            </div>
          </div>
          <label className="field-label" htmlFor="item-category">Category</label>
          <select id="item-category" value={category} onChange={(event) => setCategory(event.target.value as Category)}>
            {categories.map((option) => <option key={option}>{option}</option>)}
          </select>
          <div className="dialog-actions">
            <button type="button" className="button button-quiet" onClick={onClose}>Cancel</button>
            <button type="submit" className="button button-primary">{item ? 'Save changes' : 'Add to list'}</button>
          </div>
        </form>
      </section>
    </div>
  )
}
