'use client'

import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { ArrowLeft, Globe, RefreshCw, FileText, Mail, Loader2 } from 'lucide-react'
import { getLead, getAudit, triggerAudit, generateOutreach } from '@/lib/api'
import ScoreGauge from '@/components/ui/ScoreGauge'
import StatusBadge from '@/components/ui/StatusBadge'
import type { Lead, WebsiteAudit } from '@/types'
import { PROPOSAL_TYPES } from '@/types'
import toast from 'react-hot-toast'

export default function LeadDetailPage() {
  const params = useParams()
  const router = useRouter()
  const leadId = params.id as string

  const [lead, setLead] = useState<Lead | null>(null)
  const [audit, setAudit] = useState<WebsiteAudit | null>(null)
  const [loading, setLoading] = useState(true)
  const [auditing, setAuditing] = useState(false)
  const [outreachMsg, setOutreachMsg] = useState('')
  const [proposalType, setProposalType] = useState('redesign')
  const [generating, setGenerating] = useState(false)

  useEffect(() => {
    Promise.all([
      getLead(leadId),
      getAudit(leadId).catch(() => null),
    ]).then(([l, a]) => {
      setLead(l)
      setAudit(a)
      setLoading(false)
    })
  }, [leadId])

  const handleAudit = async () => {
    setAuditing(true)
    try {
      const result = await triggerAudit(leadId)
      toast.success(result.message)
      setTimeout(async () => {
        try {
          const a = await getAudit(leadId)
          setAudit(a)
        } catch {}
        setAuditing(false)
      }, 5000)
    } catch {
      toast.error('Failed to trigger audit')
      setAuditing(false)
    }
  }

  const handleGenerate = async () => {
    setGenerating(true)
    try {
      const result = await generateOutreach(leadId, proposalType)
      setOutreachMsg(result.message)
      toast.success('Outreach message generated')
    } catch {
      toast.error('Generation failed')
    } finally {
      setGenerating(false)
    }
  }

  if (loading) return <div className="flex items-center justify-center h-64 text-gray-400">Loading...</div>
  if (!lead) return <div className="text-center py-12 text-gray-400">Lead not found</div>

  return (
    <div className="space-y-6 max-w-4xl">
      <button onClick={() => router.back()} className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700">
        <ArrowLeft className="h-4 w-4" /> Back
      </button>

      <div className="card p-6">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-xl font-bold text-gray-900">{lead.business_name}</h1>
            <p className="text-sm text-gray-500 mt-1">{lead.industry}</p>
          </div>
          <StatusBadge status={lead.status} />
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6">
          <div>
            <label className="text-xs text-gray-400">Location</label>
            <p className="text-sm font-medium">{[lead.city, lead.country].filter(Boolean).join(', ') || '-'}</p>
          </div>
          <div>
            <label className="text-xs text-gray-400">Website</label>
            <p className="text-sm font-medium">
              {lead.website ? (
                <a href={lead.website} target="_blank" className="text-primary-600 hover:underline">{lead.website}</a>
              ) : '-'}
            </p>
          </div>
          <div>
            <label className="text-xs text-gray-400">Phone</label>
            <p className="text-sm font-medium">{lead.public_phone || '-'}</p>
          </div>
          <div>
            <label className="text-xs text-gray-400">Email</label>
            <p className="text-sm font-medium">{lead.public_email || '-'}</p>
          </div>
        </div>

        {lead.notes && (
          <div className="mt-4">
            <label className="text-xs text-gray-400">Notes</label>
            <p className="text-sm mt-1">{lead.notes}</p>
          </div>
        )}
      </div>

      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Website Audit</h2>
          {lead.website && (
            <button className="btn-secondary text-xs" onClick={handleAudit} disabled={auditing}>
              {auditing ? <Loader2 className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />}
              {auditing ? 'Auditing...' : 'Re-audit'}
            </button>
          )}
        </div>

        {audit ? (
          <div className="space-y-4">
            <div className="flex gap-4 justify-center">
              <ScoreGauge score={audit.health_score} label="Health" />
              <ScoreGauge score={audit.modernity_score} label="Modernity" />
              <ScoreGauge score={audit.conversion_score} label="Conversion" />
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {[
                { label: 'SSL', value: audit.ssl_valid ? '✓' : '✗', good: audit.ssl_valid },
                { label: 'Mobile', value: audit.mobile_responsive ? '✓' : '✗', good: audit.mobile_responsive },
                { label: 'Speed', value: audit.loading_speed_score, good: audit.loading_speed_score >= 50 },
                { label: 'SEO', value: audit.seo_score, good: audit.seo_score >= 50 },
                { label: 'Contact Form', value: audit.has_contact_form ? '✓' : '✗', good: audit.has_contact_form },
                { label: 'Booking', value: audit.has_booking_system ? '✓' : '✗', good: audit.has_booking_system },
                { label: 'WhatsApp', value: audit.has_whatsapp ? '✓' : '✗', good: audit.has_whatsapp },
                { label: 'Chatbot', value: audit.has_chatbot ? '✓' : '✗', good: audit.has_chatbot },
              ].map(item => (
                <div key={item.label} className="bg-gray-50 rounded-lg p-3 text-center">
                  <div className="text-xs text-gray-400">{item.label}</div>
                  <div className={`text-lg font-bold ${item.good ? 'text-green-600' : 'text-red-600'}`}>{item.value}</div>
                </div>
              ))}
            </div>

            {audit.recommendations && audit.recommendations.length > 0 && (
              <div>
                <h3 className="text-sm font-semibold text-gray-700 mb-2">Recommendations</h3>
                <ul className="space-y-1">
                  {audit.recommendations.map((rec: any, i: number) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-600">
                      <span className={`mt-1 h-2 w-2 rounded-full flex-shrink-0 ${
                        rec.priority === 'high' ? 'bg-red-500' : rec.priority === 'medium' ? 'bg-yellow-500' : 'bg-blue-500'
                      }`} />
                      {rec.message}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {audit.ai_report && (
              <div>
                <h3 className="text-sm font-semibold text-gray-700 mb-2">AI Analysis</h3>
                <div className="bg-gray-50 rounded-lg p-4 text-sm text-gray-700 leading-relaxed">{audit.ai_report}</div>
              </div>
            )}
          </div>
        ) : (
          <div className="text-center py-8 text-gray-400">
            <Globe className="h-8 w-8 mx-auto mb-2" />
            <p>No audit available</p>
            {lead.website && (
              <button className="btn-primary mt-3 text-xs" onClick={handleAudit} disabled={auditing}>
                {auditing ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                Run Audit
              </button>
            )}
          </div>
        )}
      </div>

      <div className="card p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <Mail className="h-5 w-5" /> AI Outreach Generator
        </h2>

        <div className="flex gap-3 mb-4">
          <select className="select flex-1" value={proposalType} onChange={e => setProposalType(e.target.value)}>
            {PROPOSAL_TYPES.map(t => (
              <option key={t} value={t}>{t.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())}</option>
            ))}
          </select>
          <button className="btn-primary" onClick={handleGenerate} disabled={generating}>
            {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileText className="h-4 w-4" />}
            Generate
          </button>
        </div>

        {outreachMsg && (
          <div className="space-y-2">
            <div className="bg-gray-50 rounded-lg p-4 text-sm text-gray-700 whitespace-pre-wrap">{outreachMsg}</div>
            <button className="btn-secondary text-xs" onClick={() => { navigator.clipboard.writeText(outreachMsg); toast.success('Copied!') }}>
              Copy to Clipboard
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
