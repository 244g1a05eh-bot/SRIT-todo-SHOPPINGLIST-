import { Pie, PieChart, Cell, ResponsiveContainer, Tooltip } from 'recharts'
import type { ShoppingItem } from '../types'

export function CompletionChart({ items, completion }: { items: ShoppingItem[]; completion: number }) {
  const data = [
    { name: 'Purchased', value: items.filter((item) => item.purchased).length, color: '#58b988' },
    { name: 'To buy', value: items.filter((item) => !item.purchased).length, color: '#e8ede9' },
  ].filter((item) => item.value > 0)

  if (!data.length) return <div className="empty-pie">Your list is empty.</div>

  return (
    <>
      <div className="purchase-pie">
        <ResponsiveContainer width={150} height={150}>
          <PieChart>
            <Pie data={data} dataKey="value" innerRadius={49} outerRadius={67} paddingAngle={3} stroke="none">
              {data.map((entry) => <Cell key={entry.name} fill={entry.color} />)}
            </Pie>
            <Tooltip contentStyle={{ border: '1px solid #e8eeea', borderRadius: 9, fontSize: 12 }} />
          </PieChart>
        </ResponsiveContainer>
        <div className="pie-center"><strong>{completion}%</strong><span>done</span></div>
      </div>
      <div className="pie-legend">
        {data.map((part) => <div key={part.name}><i style={{ background: part.color }} /><span>{part.name}</span><strong>{part.value}</strong></div>)}
      </div>
    </>
  )
}
