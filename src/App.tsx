import { lazy, Suspense, useEffect, useMemo, useRef, useState, type FormEvent, type ReactNode } from 'react'
import {
  ArrowDownRight,
  ArrowUpRight,
  BarChart3,
  Bell,
  Check,
  CheckCircle2,
  ChevronDown,
  CircleHelp,
  Clock3,
  Leaf,
  LayoutDashboard,
  Lightbulb,
  ListChecks,
  Menu,
  Plus,
  Search,
  Settings2,
  ShoppingBasket,
  ShoppingCart,
  Sparkles,
  Tag,
  Target,
  TrendingUp,
  Wallet,
  X,
  type LucideIcon,
} from 'lucide-react'
import { ItemDialog } from './components/ItemDialog'
import { useShoppingData } from './hooks/useShoppingData'
import { categories, type Category, type ShoppingItem } from './types'
import './App.css'

const SpendingChart = lazy(() => import('./components/SpendingChart').then((module) => ({ default: module.SpendingChart })))
const CompletionChart = lazy(() => import('./components/CompletionChart').then((module) => ({ default: module.CompletionChart })))

type View = 'Overview' | 'Shopping list' | 'Insights'
type ListFilter = 'All items' | 'To buy' | 'Purchased'

const categoryColors: Record<Category, string> = {
  Groceries: '#7389ff',
  Vegetables: '#50b987',
  Fruits: '#ffac62',
  Electronics: '#a184e8',
  'Personal Care': '#eb83a6',
  Household: '#57b9c9',
}

const categoryIcons: Record<Category, string> = {
  Groceries: '🛒',
  Vegetables: '🥬',
  Fruits: '🍊',
  Electronics: '🔌',
  'Personal Care': '🧴',
  Household: '🧺',
}

const navigation: { name: View; icon: LucideIcon }[] = [
  { name: 'Overview', icon: LayoutDashboard },
  { name: 'Shopping list', icon: ListChecks },
  { name: 'Insights', icon: BarChart3 },
]

const quickSuggestions = [
  { name: 'Free-range eggs', category: 'Groceries' as Category, price: 5.49 },
  { name: 'Bananas', category: 'Fruits' as Category, price: 2.49 },
  { name: 'Olive oil', category: 'Groceries' as Category, price: 11.99 },
]

function money(value: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)
}

function App() {
  const [data, setData] = useShoppingData()
  const [activeView, setActiveView] = useState<View>('Overview')
  const [filter, setFilter] = useState<ListFilter>('All items')
  const [categoryFilter, setCategoryFilter] = useState('All categories')
  const [search, setSearch] = useState('')
  const [dialogItem, setDialogItem] = useState<ShoppingItem | null | undefined>(undefined)
  const [budgetDialogOpen, setBudgetDialogOpen] = useState(false)
  const [budgetDraft, setBudgetDraft] = useState(String(data.budget))
  const [toast, setToast] = useState('')
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const toastTimer = useRef<number | undefined>(undefined)

  const total = data.items.reduce((sum, item) => sum + item.price * item.quantity, 0)
  const purchased = data.items.filter((item) => item.purchased)
  const pending = data.items.filter((item) => !item.purchased)
  const spent = purchased.reduce((sum, item) => sum + item.price * item.quantity, 0)
  const remainingBudget = data.budget - total
  const completion = data.items.length ? Math.round((purchased.length / data.items.length) * 100) : 0

  const categoryData = useMemo(() => categories.map((category) => ({
    name: category,
    amount: data.items.filter((item) => item.category === category)
      .reduce((sum, item) => sum + item.price * item.quantity, 0),
    color: categoryColors[category],
  })).filter((category) => category.amount > 0), [data.items])

  const visibleItems = useMemo(() => data.items.filter((item) => {
    const matchesText = item.name.toLowerCase().includes(search.toLowerCase())
    const matchesStatus = filter === 'All items' || (filter === 'To buy' ? !item.purchased : item.purchased)
    const matchesCategory = categoryFilter === 'All categories' || item.category === categoryFilter
    return matchesText && matchesStatus && matchesCategory
  }), [categoryFilter, data.items, filter, search])

  function notify(message: string) {
    setToast(message)
    window.clearTimeout(toastTimer.current)
    toastTimer.current = window.setTimeout(() => setToast(''), 2800)
  }

  useEffect(() => () => window.clearTimeout(toastTimer.current), [])

  function saveItem(values: Omit<ShoppingItem, 'id' | 'purchased'>) {
    if (dialogItem) {
      setData((current) => ({ ...current, items: current.items.map((item) => item.id === dialogItem.id ? { ...item, ...values } : item) }))
      notify(`${values.name} updated`)
    } else {
      const newItem: ShoppingItem = { ...values, id: crypto.randomUUID(), purchased: false }
      setData((current) => ({ ...current, items: [newItem, ...current.items] }))
      notify(`${values.name} added to your list`)
    }
    setDialogItem(undefined)
  }

  function togglePurchased(item: ShoppingItem) {
    setData((current) => ({ ...current, items: current.items.map((entry) => entry.id === item.id ? { ...entry, purchased: !entry.purchased } : entry) }))
    notify(item.purchased ? `${item.name} moved to your list` : `${item.name} marked as purchased`)
  }

  function removeItem(item: ShoppingItem) {
    if (!window.confirm(`Remove "${item.name}" from your shopping list?`)) return
    setData((current) => ({ ...current, items: current.items.filter((entry) => entry.id !== item.id) }))
    notify(`${item.name} removed`)
  }

  function addSuggestion(suggestion: typeof quickSuggestions[number]) {
    if (data.items.some((item) => item.name.toLowerCase() === suggestion.name.toLowerCase())) {
      notify(`${suggestion.name} is already on your list`)
      return
    }
    setData((current) => ({ ...current, items: [{ ...suggestion, id: crypto.randomUUID(), quantity: 1, purchased: false }, ...current.items] }))
    notify(`${suggestion.name} added to your list`)
  }

  function saveBudget(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const amount = Number(budgetDraft)
    if (!Number.isFinite(amount) || amount <= 0) return
    setData((current) => ({ ...current, budget: amount }))
    setBudgetDialogOpen(false)
    notify('Shopping budget updated')
  }

  function navigate(view: View) {
    setActiveView(view)
    setMobileMenuOpen(false)
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileMenuOpen ? 'sidebar-open' : ''}`}>
        <div className="brand">
          <div className="brand-mark"><ShoppingBasket size={21} strokeWidth={2.2} /></div>
          <span>smartcart<span className="brand-ai">.ai</span></span>
          <button className="icon-button mobile-close" onClick={() => setMobileMenuOpen(false)} aria-label="Close navigation"><X size={19} /></button>
        </div>
        <div className="workspace-switcher">
          <div className="workspace-avatar">D</div>
          <div className="workspace-copy"><strong>Darvin's space</strong><span>Personal workspace</span></div>
          <ChevronDown size={15} />
        </div>
        <span className="nav-label">WORKSPACE</span>
        <nav className="main-nav" aria-label="Main navigation">
          {navigation.map(({ name, icon: Icon }) => (
            <button key={name} onClick={() => navigate(name)} className={`nav-link ${activeView === name ? 'active' : ''}`}>
              <Icon size={18} strokeWidth={1.8} /><span>{name}</span>
              {name === 'Shopping list' && <span className="nav-count">{pending.length}</span>}
            </button>
          ))}
        </nav>
        <div className="sidebar-divider" />
        <span className="nav-label">YOUR BUDGET</span>
        <button className="budget-mini" onClick={() => { setBudgetDraft(String(data.budget)); setBudgetDialogOpen(true) }}>
          <div className="budget-mini-top"><span><Wallet size={16} /> Monthly plan</span><Settings2 size={15} /></div>
          <strong>{money(spent)} <small>of {money(data.budget)}</small></strong>
          <div className="mini-progress"><span style={{ width: `${Math.min(data.budget ? spent / data.budget * 100 : 0, 100)}%` }} /></div>
          <span className="budget-caption">{money(Math.max(data.budget - spent, 0))} left to spend</span>
        </button>
        <div className="sidebar-bottom">
          <div className="tip-card"><div className="tip-icon"><Sparkles size={16} /></div><strong>Shop a little smarter</strong><p>Small swaps can make a big difference to your weekly spend.</p><button onClick={() => navigate('Insights')}>See your insights <ArrowUpRight size={14} /></button></div>
          <button className="help-link" onClick={() => notify('You’re all set — your list saves automatically.')}><CircleHelp size={17} /> Help & support</button>
          <div className="profile-row"><div className="profile-avatar">D</div><div><strong>Darvin</strong><span>Free plan</span></div><button className="icon-button" aria-label="Profile options" onClick={() => notify('Profile settings are coming soon.')}><Settings2 size={17} /></button></div>
        </div>
      </aside>
      {mobileMenuOpen && <button className="mobile-scrim" aria-label="Close navigation" onClick={() => setMobileMenuOpen(false)} />}
      <main className="main-area">
        <header className="topbar">
          <button className="icon-button mobile-menu" onClick={() => setMobileMenuOpen(true)} aria-label="Open navigation"><Menu size={21} /></button>
          <div className="breadcrumb">Workspace <span>/</span> <strong>{activeView}</strong></div>
          <div className="topbar-actions"><span className="today-label">Your shopping workspace</span><button className="icon-button notification-button" aria-label="Notifications" onClick={() => notify('You’re up to date — no new notifications.')}><Bell size={18} /><i /></button><div className="top-avatar">D</div></div>
        </header>
        <div className="page-content">
          {activeView === 'Overview' && (
            <Overview
              items={data.items}
              pending={pending}
              purchased={purchased}
              total={total}
              spent={spent}
              budget={data.budget}
              remainingBudget={remainingBudget}
              completion={completion}
              categoryData={categoryData}
              onAdd={() => setDialogItem(null)}
              onNavigate={navigate}
              onToggle={togglePurchased}
              onSetBudget={() => { setBudgetDraft(String(data.budget)); setBudgetDialogOpen(true) }}
              onAddSuggestion={addSuggestion}
              onNotify={notify}
            />
          )}
          {activeView === 'Shopping list' && (
            <ShoppingList
              items={visibleItems}
              allCount={data.items.length}
              filter={filter}
              search={search}
              categoryFilter={categoryFilter}
              onFilterChange={setFilter}
              onSearchChange={setSearch}
              onCategoryChange={setCategoryFilter}
              onAdd={() => setDialogItem(null)}
              onEdit={(item) => setDialogItem(item)}
              onToggle={togglePurchased}
              onRemove={removeItem}
            />
          )}
          {activeView === 'Insights' && (
            <Insights
              categoryData={categoryData}
              items={data.items}
              total={total}
              spent={spent}
              budget={data.budget}
              completion={completion}
              onSetBudget={() => { setBudgetDraft(String(data.budget)); setBudgetDialogOpen(true) }}
              onNotify={notify}
            />
          )}
        </div>
      </main>
      {dialogItem !== undefined && <ItemDialog item={dialogItem ?? undefined} onClose={() => setDialogItem(undefined)} onSave={saveItem} />}
      {budgetDialogOpen && (
        <div className="dialog-backdrop" onMouseDown={(event) => event.target === event.currentTarget && setBudgetDialogOpen(false)}>
          <section className="dialog budget-dialog" role="dialog" aria-modal="true" aria-labelledby="budget-dialog-title">
            <div className="dialog-heading"><div><span className="eyebrow">KEEP YOUR SPENDING ON TRACK</span><h2 id="budget-dialog-title">Set your budget</h2></div><button className="icon-button" onClick={() => setBudgetDialogOpen(false)} aria-label="Close dialog"><X size={19} /></button></div>
            <p className="dialog-description">Choose a total budget for this shopping plan. You can update it whenever you need.</p>
            <form onSubmit={saveBudget}><label className="field-label" htmlFor="budget-amount">Shopping budget</label><div className="input-prefix budget-input"><span>$</span><input id="budget-amount" autoFocus type="number" min="1" max="1000000" step="0.01" required value={budgetDraft} onChange={(event) => setBudgetDraft(event.target.value)} /></div><div className="dialog-actions"><button type="button" className="button button-quiet" onClick={() => setBudgetDialogOpen(false)}>Cancel</button><button type="submit" className="button button-primary">Save budget</button></div></form>
          </section>
        </div>
      )}
      {toast && <div className="toast" role="status"><span><Check size={15} /></span>{toast}</div>}
    </div>
  )
}

type OverviewProps = {
  items: ShoppingItem[]
  pending: ShoppingItem[]
  purchased: ShoppingItem[]
  total: number
  spent: number
  budget: number
  remainingBudget: number
  completion: number
  categoryData: { name: Category; amount: number; color: string }[]
  onAdd: () => void
  onNavigate: (view: View) => void
  onToggle: (item: ShoppingItem) => void
  onSetBudget: () => void
  onAddSuggestion: (suggestion: typeof quickSuggestions[number]) => void
  onNotify: (message: string) => void
}

function Overview(props: OverviewProps) {
  const { items, pending, purchased, total, spent, budget, remainingBudget, completion, categoryData, onAdd, onNavigate, onToggle, onSetBudget, onAddSuggestion, onNotify } = props
  const budgetPercent = budget ? spent / budget * 100 : 0
  const isOverBudget = total > budget
  const suggestionsToShow = quickSuggestions.filter((suggestion) => !items.some((item) => item.name.toLowerCase() === suggestion.name.toLowerCase())).slice(0, 2)

  return (
    <>
      <div className="page-heading">
        <div><div className="eyebrow-with-dot"><span /> YOUR PERSONAL SHOPPING ASSISTANT</div><h1>Good afternoon, Darvin <span className="wave">✦</span></h1><p>Here's what's happening with your shopping today.</p></div>
        <button className="button button-primary" onClick={onAdd}><Plus size={17} /> Add an item</button>
      </div>
      <div className="metric-grid">
        <MetricCard label="List estimate" value={money(total)} detail={`${items.length} items on your list`} icon={ShoppingCart} color="green" badge={<span className="metric-positive"><TrendingUp size={13} /> Planned</span>} />
        <MetricCard label="Already purchased" value={money(spent)} detail={`${purchased.length} of ${items.length} items`} icon={CheckCircle2} color="blue" badge={purchased.length > 0 ? <span className="metric-positive"><ArrowUpRight size={13} /> {completion}% done</span> : <span className="metric-muted">Just getting started</span>} />
        <MetricCard label="Still to buy" value={String(pending.length).padStart(2, '0')} detail="items left on your list" icon={Clock3} color="amber" badge={<span className="metric-muted">{pending.length ? 'Ready when you are' : 'All caught up'}</span>} />
        <MetricCard label="Budget remaining" value={money(remainingBudget)} detail={`${money(budget)} total budget`} icon={Wallet} color={remainingBudget < 0 ? 'red' : 'purple'} badge={remainingBudget < 0 ? <span className="metric-danger"><ArrowDownRight size={13} /> Over budget</span> : <span className="metric-positive"><Target size={13} /> On track</span>} />
      </div>
      <div className="dashboard-grid">
        <section className="card spending-card">
          <div className="card-header"><div><div className="card-title-row"><h2>Spending overview</h2><span className="live-pill"><i /> LIVE PLAN</span></div><p>See how your estimated spend compares to budget.</p></div><button className="text-button" onClick={onSetBudget}>Edit budget <ArrowUpRight size={14} /></button></div>
          <div className="spending-summary"><div><span className="subtle-label">ESTIMATED TOTAL</span><strong>{money(total)}</strong><span className="spending-subline">{money(spent)} purchased <span>·</span> {money(Math.max(total - spent, 0))} remaining</span></div><div className={`budget-status ${isOverBudget ? 'status-warning' : ''}`}><span className="status-icon">{isOverBudget ? <ArrowDownRight size={17} /> : <Check size={16} />}</span><div><strong>{isOverBudget ? `${money(total - budget)} over plan` : 'Looking good'}</strong><span>{isOverBudget ? 'A few items push you past budget' : `${money(Math.max(budget - total, 0))} under budget`}</span></div></div></div>
          <div className="budget-track" aria-label={`Purchased spending is ${Math.round(budgetPercent)} percent of budget`}><span className={budgetPercent > 100 ? 'track-over' : ''} style={{ width: `${Math.min(budgetPercent, 100)}%` }} /></div>
          <div className="progress-labels"><span>Spent <strong>{money(spent)}</strong></span><span>Budget <strong>{money(budget)}</strong></span></div>
          <div className="spending-chart">
            <div className="chart-caption"><span><i className="legend-dot planned-dot" /> Estimated by category</span><span className="chart-total">{money(total)} planned</span></div>
            {categoryData.length ? <Suspense fallback={<div className="chart-empty">Loading spending chart…</div>}><SpendingChart data={categoryData} /></Suspense> : <div className="chart-empty">Add items to see your spending breakdown.</div>}
          </div>
        </section>
        <section className="card checklist-card">
          <div className="card-header"><div><h2>Shopping progress</h2><p>A little progress goes a long way.</p></div><button className="icon-button subtle-icon" onClick={() => onNavigate('Shopping list')} aria-label="Open shopping list"><ArrowUpRight size={17} /></button></div>
          <div className="progress-visual"><div className="progress-ring" style={{ '--progress': `${completion * 3.6}deg` } as React.CSSProperties}><div><strong>{completion}%</strong><span>complete</span></div></div><div className="progress-stats"><div><span className="progress-legend purchased-legend" /><span>Purchased</span><strong>{purchased.length}</strong></div><div><span className="progress-legend pending-legend" /><span>To buy</span><strong>{pending.length}</strong></div></div></div>
          <div className="checklist-divider" />
          <div className="list-preview-heading"><strong>Up next</strong><button className="text-button" onClick={() => onNavigate('Shopping list')}>View list <ArrowUpRight size={13} /></button></div>
          {pending.slice(0, 3).map((item) => <button key={item.id} className="preview-item" onClick={() => onToggle(item)}><span className="preview-check" /><span className="preview-emoji">{categoryIcons[item.category]}</span><span className="preview-name">{item.name}<small>{item.quantity} {item.quantity === 1 ? 'item' : 'items'} · {item.category}</small></span><strong>{money(item.price * item.quantity)}</strong></button>)}
          {!pending.length && <div className="all-done"><span><Check size={17} /></span>All done! Your list is complete.</div>}
        </section>
      </div>
      <div className="bottom-grid">
        <section className="card category-card">
          <div className="card-header"><div><h2>Spending by category</h2><p>Where your shopping budget is going.</p></div><button className="text-button" onClick={() => onNavigate('Insights')}>Full insights <ArrowUpRight size={14} /></button></div>
          {categoryData.length ? <div className="category-list">{categoryData.slice(0, 4).map((category) => {
            const percent = total ? category.amount / total * 100 : 0
            return <div className="category-row" key={category.name}><span className="category-emoji">{categoryIcons[category.name]}</span><span className="category-name">{category.name}</span><div className="category-meter"><span style={{ width: `${percent}%`, background: category.color }} /></div><strong>{money(category.amount)}</strong><small>{Math.round(percent)}%</small></div>
          })}</div> : <div className="chart-empty">Your category breakdown will show here once you add items.</div>}
        </section>
        <section className="card suggestions-card">
          <div className="card-header"><div><div className="card-title-row"><h2>Smart suggestions</h2><span className="sparkle-small"><Sparkles size={13} /></span></div><p>Little ideas to make your next shop easier.</p></div><button className="text-button" onClick={() => onNotify('Suggestions are based on popular shopping essentials.')}>How it works <CircleHelp size={13} /></button></div>
          {total > budget && <div className="budget-insight"><span><Lightbulb size={15} /></span><p>Your list is <strong>{money(total - budget)} over budget.</strong> Review a few items before checkout.</p></div>}
          {suggestionsToShow.map((suggestion) => <div className="suggestion-row" key={suggestion.name}><span className="suggestion-icon">{categoryIcons[suggestion.category]}</span><span className="suggestion-copy"><strong>{suggestion.name}</strong><small>Popular in {suggestion.category}</small></span><span className="suggestion-price">{money(suggestion.price)}</span><button className="suggestion-add" onClick={() => onAddSuggestion(suggestion)} aria-label={`Add ${suggestion.name}`}><Plus size={16} /></button></div>)}
          {!suggestionsToShow.length && <div className="all-done suggestions-done"><span><Check size={17} /></span>You’ve added all of today’s picks.</div>}
        </section>
      </div>
    </>
  )
}

function MetricCard({ label, value, detail, icon: Icon, color, badge }: { label: string; value: string; detail: string; icon: LucideIcon; color: string; badge: ReactNode }) {
  return <section className="metric-card"><div className="metric-top"><span>{label}</span><span className={`metric-icon metric-icon-${color}`}><Icon size={18} strokeWidth={1.8} /></span></div><div className="metric-main"><strong>{value}</strong>{badge}</div><span className="metric-detail">{detail}</span></section>
}

type ShoppingListProps = {
  items: ShoppingItem[]
  allCount: number
  filter: ListFilter
  search: string
  categoryFilter: string
  onFilterChange: (filter: ListFilter) => void
  onSearchChange: (search: string) => void
  onCategoryChange: (category: string) => void
  onAdd: () => void
  onEdit: (item: ShoppingItem) => void
  onToggle: (item: ShoppingItem) => void
  onRemove: (item: ShoppingItem) => void
}

function ShoppingList({ items, allCount, filter, search, categoryFilter, onFilterChange, onSearchChange, onCategoryChange, onAdd, onEdit, onToggle, onRemove }: ShoppingListProps) {
  const filters: ListFilter[] = ['All items', 'To buy', 'Purchased']
  return (
    <>
      <div className="page-heading list-heading"><div><div className="eyebrow-with-dot"><span /> YOUR SHOPPING, AT A GLANCE</div><h1>Shopping list</h1><p>Keep everything you need in one thoughtful list.</p></div><button className="button button-primary" onClick={onAdd}><Plus size={17} /> Add an item</button></div>
      <div className="list-summary-strip"><div><span className="strip-icon strip-green"><ShoppingBasket size={17} /></span><div><strong>{allCount} items</strong><small>on your shopping list</small></div></div><div className="strip-divider" /><div><span className="strip-icon strip-blue"><CheckCircle2 size={17} /></span><div><strong>{items.filter((item) => item.purchased).length} purchased</strong><small>making progress</small></div></div><div className="strip-divider" /><div><span className="strip-icon strip-orange"><Tag size={17} /></span><div><strong>{new Set(items.map((item) => item.category)).size} categories</strong><small>nicely organized</small></div></div></div>
      <section className="card full-list-card">
        <div className="list-toolbar"><div className="filter-tabs">{filters.map((option) => <button key={option} className={filter === option ? 'selected' : ''} onClick={() => onFilterChange(option)}>{option}{option === 'All items' && <span>{allCount}</span>}</button>)}</div><div className="list-controls"><label className="search-field"><Search size={16} /><input placeholder="Search items..." aria-label="Search items" value={search} onChange={(event) => onSearchChange(event.target.value)} />{search && <button className="clear-search" onClick={() => onSearchChange('')} aria-label="Clear search"><X size={13} /></button>}</label><select className="category-select" aria-label="Filter by category" value={categoryFilter} onChange={(event) => onCategoryChange(event.target.value)}><option>All categories</option>{categories.map((category) => <option key={category}>{category}</option>)}</select></div></div>
        <div className="items-table">        <div className="table-header"><span /><span>PRODUCT</span><span>CATEGORY</span><span>QUANTITY</span><span>PRICE</span><span>STATUS</span><span /></div>
          {items.map((item) => <div className={`table-row ${item.purchased ? 'row-purchased' : ''}`} key={item.id}><button className={`item-check ${item.purchased ? 'checked' : ''}`} onClick={() => onToggle(item)} aria-label={item.purchased ? `Mark ${item.name} as to buy` : `Mark ${item.name} as purchased`}>{item.purchased && <Check size={13} />}</button><div className="item-product"><span className="product-emoji">{categoryIcons[item.category]}</span><div><strong>{item.name}</strong><small>{money(item.price)} per item</small></div></div><span className="category-pill"><i style={{ background: categoryColors[item.category] }} />{item.category}</span><span className="quantity-cell">{item.quantity}</span><strong className="price-cell">{money(item.price * item.quantity)}</strong><span className={`status-pill ${item.purchased ? 'status-purchased' : ''}`}><i />{item.purchased ? 'Purchased' : 'To buy'}</span><div className="row-actions"><button className="icon-button" onClick={() => onEdit(item)} aria-label={`Edit ${item.name}`}><Settings2 size={15} /></button><button className="icon-button delete-action" onClick={() => onRemove(item)} aria-label={`Remove ${item.name}`}><X size={16} /></button></div></div>)}
          {!items.length && <div className="empty-state"><div className="empty-icon"><ShoppingBasket size={23} /></div><strong>{allCount ? 'No matching items' : 'Your list is looking a little empty'}</strong><p>{allCount ? 'Try adjusting your search or filters.' : 'Add your first item and we’ll help keep your shop organized.'}</p>{!allCount && <button className="button button-primary" onClick={onAdd}><Plus size={16} /> Add your first item</button>}</div>}
          <div className="list-footer"><span>Showing {items.length} of {allCount} items</span><span>Totals update automatically <Sparkles size={13} /></span></div>
        </div>
      </section>
    </>
  )
}

type InsightsProps = {
  categoryData: { name: Category; amount: number; color: string }[]
  items: ShoppingItem[]
  total: number
  spent: number
  budget: number
  completion: number
  onSetBudget: () => void
  onNotify: (message: string) => void
}

function Insights({ categoryData, items, total, spent, budget, completion, onSetBudget, onNotify }: InsightsProps) {
  const overBudget = total > budget
  return (
    <>
      <div className="page-heading"><div><div className="eyebrow-with-dot"><span /> YOUR SHOPPING, DECODED</div><h1>Insights</h1><p>A clearer picture of your spending and shopping habits.</p></div><button className="button button-secondary" onClick={() => onNotify('Your latest insights are already up to date.')}><TrendingUp size={16} /> Updated just now</button></div>
      <div className="insights-summary">
        <div className="insight-summary-card"><span className="insight-icon green-insight"><Wallet size={18} /></span><span>PLANNED SPEND</span><strong>{money(total)}</strong><small>{money(budget - total)} {overBudget ? 'over' : 'under'} your budget</small></div>
        <div className="insight-summary-card"><span className="insight-icon blue-insight"><ShoppingCart size={18} /></span><span>ALREADY SPENT</span><strong>{money(spent)}</strong><small>{items.filter((item) => item.purchased).length} items picked up</small></div>
        <div className="insight-summary-card"><span className="insight-icon orange-insight"><Leaf size={18} /></span><span>SHOPPING PROGRESS</span><strong>{completion}%</strong><small>{items.filter((item) => !item.purchased).length} items still to go</small></div>
      </div>
      <div className="insights-grid">
        <section className="card insight-chart-card"><div className="card-header"><div><h2>Estimated spend by category</h2><p>How your planned spend is distributed.</p></div><span className="chart-period"><span /> This list <ChevronDown size={13} /></span></div>{categoryData.length ? <><div className="large-chart"><Suspense fallback={<div className="chart-empty">Loading spending chart…</div>}><SpendingChart data={categoryData} large /></Suspense></div><div className="insights-category-list">{categoryData.map((category) => <div key={category.name}><span className="insight-cat-dot" style={{ background: category.color }} />{category.name}<strong>{money(category.amount)}</strong><small>{total ? Math.round(category.amount / total * 100) : 0}%</small></div>)}</div></> : <div className="empty-state chart-empty-large"><div className="empty-icon"><BarChart3 size={22} /></div><strong>No spending data yet</strong><p>Add items to your shopping list to see your category breakdown.</p></div>}</section>
        <div className="insight-side-column">
          <section className="card purchase-chart-card"><div className="card-header"><div><h2>List completion</h2><p>Purchased vs. still to buy.</p></div></div><div className="purchase-chart-wrap"><Suspense fallback={<div className="empty-pie">Loading completion chart…</div>}><CompletionChart items={items} completion={completion} /></Suspense></div></section>
          <section className="card budget-insight-card"><div className="budget-insight-title"><span><Target size={17} /></span><strong>Budget check-in</strong></div><div className="budget-numbers"><strong>{money(total)}</strong><span>planned of {money(budget)}</span></div><div className="budget-track"><span className={total > budget ? 'track-over' : ''} style={{ width: `${Math.min(budget ? total / budget * 100 : 0, 100)}%` }} /></div><p>{overBudget ? <>You’re <strong>{money(total - budget)} over budget.</strong> Consider editing or removing a few items.</> : <>You’re <strong>{money(budget - total)} under budget.</strong> Nice work keeping your plan balanced.</>}</p><button className="text-button" onClick={onSetBudget}>Adjust your budget <ArrowUpRight size={13} /></button></section>
        </div>
      </div>
      <section className="insight-footnote"><Sparkles size={15} /><span>SmartCart estimates use the prices and quantities you add. Update an item anytime to keep your insights useful.</span></section>
    </>
  )
}

export default App
