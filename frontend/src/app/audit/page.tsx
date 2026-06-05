'use client'

import { useEffect, useState } from 'react'
import { getLeads, getAudit } from '@/lib/api'
import ScoreGauge from '@/components/ui/ScoreGauge'
import type { Lead, WebsiteAudit } from '@/types'
import Link from 'next/link'

interface LeadWithAudit extends Lead {
  audit_data?: WebsiteAudit
}

export default function AuditPage() {
  const [leads, setLeads] = useState<LeadWithAudit[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getLeads({ page_size: 100 }).then(async (result) => {
      const items: LeadWithAudit[] = []
      for (const lead of result.items) {
        try {
          const audit = await getAudit(lead.id)
          items.push({ ...lead, audit_data: audit })
        } catch {
          items.push(lead)
        }
      }
      setLeads(items)
      setLoading(false)
    })
  }, [])

  if (loading) return <div className="flex items-center justify-center h-64 text-gray-400">Loading audits...</div>

  const withAudit = leads.filter(l => l.audit_data)
  const noAudit = leads.filter(l => !l.audit_data)

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Website Audits</h1>
        <p className="text-sm text-gray-500 mt-1">{withAudit.length} businesses analyzed</p>
      </div>

      {withAudit.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {withAudit.map(lead => (
            <Link key={lead.id} href={`/leads/${lead.id}`} className="card p-4 hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h3 className="font-semibold text-gray-900 text-sm">{lead.business_name}</h3>
                  <p className="text-xs text-gray-400">{lead.industry} — {[lead.city, lead.country].filter(Boolean).join(', ')}</p>
                </div>
              </div>

              <div className="flex gap-3 justify-center mb-3">
                <ScoreGauge score={lead.audit_data!.health_score} label="Health" size="sm" />
                <ScoreGauge score={lead.audit_data!.modernity_score} label="Modern" size="sm" />
                <ScoreGauge score={lead.audit_data!.conversion_score} label="Conversion" size="sm" />
              </div>

              <div className="flex flex-wrap gap-1.5">
                {[
                  { key: 'ssl_valid', label: 'SSL' },
                  { key: 'mobile_responsive', label: 'Mobile' },
                  { key: 'has_contact_form', label: 'Form' },
                  { key: 'has_booking_system', label: 'Booking' },
                  { key: 'has_whatsapp', label: 'WA' },
                  { key: 'has_chatbot', label: 'Chat' },
                ].map(({ key, label }) => (
                  <span
                    key={key}
                    className={`text-xs px-2 py-0.5 rounded-full ${
                      (lead.audit_data as any)[key] ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
                    }`}
                  >
                    {label}
                  </span>
                ))}
              </div>
            </Link>
          ))}
        </div>
      ) : (
        <div className="card p-8 text-center text-gray-400">
          <p>No audits yet. Run a discovery search or manually audit leads.</p>
        </div>
      )}

      {noAudit.length > 0 && (
        <div className="card p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-2">Pending Audit ({noAudit.length})</h3>
          <div className="text-sm text-gray-500">
            {noAudit.map(l => (
              <span key={l.id} className="inline-block bg-gray-100 rounded px-2 py-1 mr-2 mb-2">{l.business_name}</span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
