'use client'

import { useEffect, useState, useCallback } from 'react'
import { Plus, Filter, Search, Trash2, RefreshCw, Loader2 } from 'lucide-react'
import { getLeads, deleteLead, updateLead, getExportUrl } from '@/lib/api'
import StatusBadge from '@/components/ui/StatusBadge'
import ExportButtons from '@/components/ui/ExportButtons'
import type { Lead, LeadListResponse, Industry } from '@/types'
import { INDUSTRIES, LEAD_STATUSES } from '@/types'
import toast from 'react-hot-toast'
import Link from 'next/link'

export default function LeadsPage() {
  const [data, setData] = useState<LeadListResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [industryFilter, setIndustryFilter] = useState('')
  const [countryFilter, setCountryFilter] = useState('')

  const fetchLeads = useCallback(async () => {
    setLoading(true)
    try {
      const result = await getLeads({
        page, page_size: 50, search: search || undefined,
        status: statusFilter || undefined,
        industry: industryFilter || undefined,
        country: countryFilter || undefined,
      })
      setData(result)
    } catch {
      toast.error('Failed to load leads')
    } finally {
      setLoading(false)
    }
  }, [page, search, statusFilter, industryFilter, countryFilter])

  useEffect(() => { fetchLeads() }, [fetchLeads])

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this lead?')) return
    try {
      await deleteLead(id)
      toast.success('Lead deleted')
      fetchLeads()
    } catch {
      toast.error('Delete failed')
    }
  }

  const handleStatusChange = async (id: string, status: string) => {
    try {
      await updateLead(id, { status } as any)
      toast.success('Status updated')
      fetchLeads()
    } catch {
      toast.error('Update failed')
    }
  }

  if (!data) return <div className="flex items-center justify-center h-64 text-gray-400">Loading...</div>

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Leads</h1>
          <p className="text-sm text-gray-500 mt-1">{data.total} total leads</p>
        </div>
        <div className="flex items-center gap-2">
          <ExportButtons filters={{ status: statusFilter, industry: industryFilter, country: countryFilter }} />
          <button onClick={fetchLeads} className="btn-secondary"><RefreshCw className="h-4 w-4" /></button>
        </div>
      </div>

      <div className="card p-4">
        <div className="flex flex-wrap gap-3 items-center">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input className="input pl-9" placeholder="Search by name..." value={search} onChange={e => setSearch(e.target.value)} />
          </div>
          <select className="select w-36" value={statusFilter} onChange={e => setStatusFilter(e.target.value)}>
            <option value="">All Status</option>
            {LEAD_STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
          </select>
          <select className="select w-40" value={industryFilter} onChange={e => setIndustryFilter(e.target.value)}>
            <option value="">All Industries</option>
            {INDUSTRIES.map(ind => <option key={ind} value={ind}>{ind}</option>)}
          </select>
          <input className="input w-36" placeholder="Country..." value={countryFilter} onChange={e => setCountryFilter(e.target.value)} />
        </div>
      </div>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-gray-50 border-b border-gray-200">
                <th className="text-left px-4 py-3 font-medium text-gray-600">Business</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Industry</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Location</th>
                <th className="text-center px-4 py-3 font-medium text-gray-600">Website Score</th>
                <th className="text-center px-4 py-3 font-medium text-gray-600">Opp. Score</th>
                <th className="text-center px-4 py-3 font-medium text-gray-600">Status</th>
                <th className="text-right px-4 py-3 font-medium text-gray-600">Actions</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map(lead => (
                <tr key={lead.id} className="border-b border-gray-100 hover:bg-gray-50">
                  <td className="px-4 py-3">
                    <Link href={`/leads/${lead.id}`} className="font-medium text-primary-600 hover:underline">
                      {lead.business_name}
                    </Link>
                    {lead.website && <div className="text-xs text-gray-400 truncate max-w-[200px]">{lead.website}</div>}
                  </td>
                  <td className="px-4 py-3 text-gray-600">{lead.industry}</td>
                  <td className="px-4 py-3 text-gray-600">{[lead.city, lead.country].filter(Boolean).join(', ') || '-'}</td>
                  <td className="px-4 py-3 text-center">
                    <span className={`font-bold ${(lead.website_score || 0) >= 70 ? 'text-green-600' : (lead.website_score || 0) >= 40 ? 'text-yellow-600' : 'text-red-600'}`}>
                      {lead.website_score ?? '-'}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-center">
                    <span className={`font-bold ${(lead.opportunity_score || 0) >= 80 ? 'text-red-600' : (lead.opportunity_score || 0) >= 60 ? 'text-yellow-600' : 'text-green-600'}`}>
                      {lead.opportunity_score ?? '-'}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-center">
                    <select
                      className="text-xs border border-gray-300 rounded px-2 py-1"
                      value={lead.status}
                      onChange={e => handleStatusChange(lead.id, e.target.value)}
                    >
                      {LEAD_STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
                    </select>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button onClick={() => handleDelete(lead.id)} className="text-gray-400 hover:text-red-600 p-1">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
              {data.items.length === 0 && (
                <tr><td colSpan={7} className="text-center py-8 text-gray-400">No leads found</td></tr>
              )}
            </tbody>
          </table>
        </div>

        {data.total > data.page_size && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-gray-200">
            <span className="text-sm text-gray-500">Page {data.page} of {Math.ceil(data.total / data.page_size)}</span>
            <div className="flex gap-2">
              <button className="btn-secondary text-xs" disabled={page <= 1} onClick={() => setPage(p => p - 1)}>Previous</button>
              <button className="btn-secondary text-xs" disabled={page >= Math.ceil(data.total / data.page_size)} onClick={() => setPage(p => p + 1)}>Next</button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
