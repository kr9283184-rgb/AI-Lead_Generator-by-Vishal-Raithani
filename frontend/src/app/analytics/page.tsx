'use client'

import { useEffect, useState } from 'react'
import { BarChart3, Globe, Building2, Users, Target, AlertTriangle } from 'lucide-react'
import MetricCard from '@/components/ui/MetricCard'
import { getAnalyticsSummary, getLeadsByCountry, getLeadsByIndustry } from '@/lib/api'
import type { AnalyticsSummary, CountryStat, IndustryStat } from '@/types'
import dynamic from 'next/dynamic'

const BarChart = dynamic(() => import('@/components/charts/BarChart'), { ssr: false })
const PieChart = dynamic(() => import('@/components/charts/PieChart'), { ssr: false })

export default function AnalyticsPage() {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null)
  const [byCountry, setByCountry] = useState<CountryStat[]>([])
  const [byIndustry, setByIndustry] = useState<IndustryStat[]>([])

  useEffect(() => {
    Promise.all([getAnalyticsSummary(), getLeadsByCountry(), getLeadsByIndustry()])
      .then(([s, c, i]) => { setSummary(s); setByCountry(c); setByIndustry(i) })
  }, [])

  if (!summary) return <div className="flex items-center justify-center h-64 text-gray-400">Loading analytics...</div>

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
        <p className="text-sm text-gray-500 mt-1">Deep dive into your lead data</p>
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
            <Globe className="h-4 w-4" /> Leads by Country
          </h3>
          {byCountry.length > 0 ? <BarChart data={byCountry.map(d => ({ name: d.country, value: d.count }))} /> : <p className="text-sm text-gray-400">No data</p>}
        </div>
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-700 mb-4 flex items-center gap-2">
            <Building2 className="h-4 w-4" /> Leads by Industry
          </h3>
          {byIndustry.length > 0 ? <PieChart data={byIndustry.map(d => ({ name: d.industry, value: d.count }))} /> : <p className="text-sm text-gray-400">No data</p>}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-700 mb-4">Status Distribution</h3>
          <div className="space-y-3">
            {Object.entries(summary.status_counts).map(([status, count]) => {
              const pct = summary.total_leads > 0 ? ((count / summary.total_leads) * 100).toFixed(1) : '0'
              return (
                <div key={status} className="flex items-center gap-3">
                  <span className="text-sm capitalize text-gray-600 w-24">{status}</span>
                  <div className="flex-1 bg-gray-100 rounded-full h-2.5">
                    <div
                      className="bg-primary-500 h-2.5 rounded-full transition-all"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                  <span className="text-sm font-medium text-gray-700 w-16 text-right">{count} ({pct}%)</span>
                </div>
              )
            })}
          </div>
        </div>

        <div className="card p-5">
          <h3 className="text-sm font-semibold text-gray-700 mb-4">Opportunity Distribution</h3>
          <div className="grid grid-cols-3 gap-4 text-center">
            <div className="bg-red-50 rounded-lg p-4">
              <div className="text-2xl font-bold text-red-600">{summary.high_opportunity}</div>
              <div className="text-xs text-red-600 mt-1">Hot (85+)</div>
            </div>
            <div className="bg-yellow-50 rounded-lg p-4">
              <div className="text-2xl font-bold text-yellow-600">
                {summary.total_leads - summary.high_opportunity - (summary.total_leads - summary.high_opportunity - summary.poor_website > 0 ? 0 : 0)}
              </div>
              <div className="text-xs text-yellow-600 mt-1">Warm (60-84)</div>
            </div>
            <div className="bg-gray-50 rounded-lg p-4">
              <div className="text-2xl font-bold text-gray-600">{summary.total_leads - summary.high_opportunity - summary.poor_website}</div>
              <div className="text-xs text-gray-600 mt-1">Cold (&lt;60)</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
