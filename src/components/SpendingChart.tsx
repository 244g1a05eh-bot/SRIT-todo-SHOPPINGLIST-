import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { Category } from '../types'

type SpendPoint = { name: Category; amount: number; color: string }

function money(value: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)
}

export function SpendingChart({ data, large = false }: { data: SpendPoint[]; large?: boolean }) {
  return (
    <ResponsiveContainer width="100%" height={large ? 270 : 140}>
      <BarChart data={data} margin={large ? { top: 18, right: 18, left: 0, bottom: 2 } : { top: 16, right: 4, left: -18, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke="#edf0f1" strokeDasharray="3 5" />
        <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#8b94a2', fontSize: large ? 11 : 10 }} interval={0} />
        <YAxis axisLine={false} tickLine={false} tick={{ fill: '#a0a7b2', fontSize: large ? 11 : 10 }} tickFormatter={(value: number) => `$${value}`} />
        <Tooltip
          cursor={{ fill: '#f5f8f6' }}
          formatter={(value) => [money(Number(value)), 'Estimated']}
          contentStyle={{ border: '1px solid #e8eeea', borderRadius: 10, fontSize: 12, boxShadow: '0 8px 24px #172b2412' }}
        />
        <Bar dataKey="amount" radius={[5, 5, 0, 0]} maxBarSize={large ? 48 : 34}>
          {data.map((entry) => <Cell key={entry.name} fill={entry.color} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
