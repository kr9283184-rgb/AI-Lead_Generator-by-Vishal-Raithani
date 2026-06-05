'use client'

import { useEffect, useState } from 'react'
import { Users, Target, Globe, AlertTriangle, BarChart3, Building2 } from 'lucide-react'
import MetricCard from '@/components/ui/MetricCard'
import { getAnalyticsSummary, getLeadsByCountry, getLeadsByIndustry } from '@/lib/api'
import type { AnalyticsSummary, CountryStat, IndustryStat } from '@/types'
import dynamic from 'next/dynamic'

const BarChart = dynamic(() => import('@/components/charts/BarChart'), { ssr: false })
const PieChart = dynamic(() => import('@/components/charts/PieChart'), { ssr: false })

export default function DashboardPage() {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null)
  const [byCountry, setByCountry] = useState<CountryStat[]>([])
  const [byIndustry, setByIndustry] = useState<IndustryStat[]>([])

  useEffect(() => {
    Promise.all([
      getAnalyticsSummary(),
      getLeadsByCountry(),
      getLeadsByIndustry(),
    ]).then(([s, c, i]) => {
      setSummary(s)
      setByCountry(c)
      setByIndustry(i)
    })
  }, [])

  if (!summary) return <div className="flex items-center justify-center h-64 text-gray-400">Loading dashboard...</div>

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-sm text-gray-500 mt-1">Overview of your lead generation and website audit platform</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard title="Total Leads" value={summary.total_leads} icon={<Users className="h-5 w-5" />} color="blue" />
        <MetricCard title="High Opportunity" value={summary.high_opportunity} icon={<Target className="h-5 w-5" />} color="green" />
        <MetricCard title="No Website" value={summary.no_website} icon={<Globe className="h-5 w-5" />} color="red" />
        <MetricCard title="Poor Website" value={summary.poor_website} icon={<AlertTriangle className="h-5 w-5" />} color="yellow" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-700 mb-4 flex items-center gap-2">
            <BarChart3 className="h-4 w-4" /> Leads by Country
          </h3>
          {byCountry.length > 0 ? (
            <BarChart data={byCountry.map(d => ({ name: d.country, value: d.count }))} />
          ) : (
            <p className="text-sm text-gray-400">No data yet</p>
          )}
        </div>

        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-700 mb-4 flex items-center gap-2">
            <Building2 className="h-4 w-4" /> Leads by Industry
          </h3>
          {byIndustry.length > 0 ? (
            <PieChart data={byIndustry.map(d => ({ name: d.industry, value: d.count }))} />
          ) : (
            <p className="text-sm text-gray-400">No data yet</p>
          )}
        </div>
      </div>

      <div className="card p-5">
        <h3 className="text-sm font-semibold text-gray-700 mb-3">Lead Status Breakdown</h3>
        <div className="flex flex-wrap gap-3">
          {Object.entries(summary.status_counts).map(([status, count]) => (
            <div key={status} className="flex items-center gap-2 bg-gray-50 px-3 py-2 rounded-lg">
              <span className="text-sm capitalize text-gray-600">{status}:</span>
              <span className="font-bold text-gray-900">{count}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
