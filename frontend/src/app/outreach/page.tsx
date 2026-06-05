'use client'

import { useState } from 'react'
import { Mail, Send, Loader2, Copy, Check } from 'lucide-react'
import { getLeads, generateOutreach } from '@/lib/api'
import type { Lead } from '@/types'
import { PROPOSAL_TYPES } from '@/types'
import toast from 'react-hot-toast'

export default function OutreachPage() {
  const [leads, setLeads] = useState<Lead[]>([])
  const [loading, setLoading] = useState(false)
  const [selectedId, setSelectedId] = useState('')
  const [proposalType, setProposalType] = useState('redesign')
  const [message, setMessage] = useState('')
  const [generating, setGenerating] = useState(false)
  const [copied, setCopied] = useState(false)

  const loadLeads = async () => {
    setLoading(true)
    try {
      const result = await getLeads({ page_size: 200 })
      setLeads(result.items)
    } catch {
      toast.error('Failed to load leads')
    } finally {
      setLoading(false)
    }
  }

  const handleGenerate = async () => {
    if (!selectedId) {
      toast.error('Select a lead first')
      return
    }
    setGenerating(true)
    try {
      const result = await generateOutreach(selectedId, proposalType)
      setMessage(result.message)
      toast.success('Message generated')
    } catch {
      toast.error('Generation failed')
    } finally {
      setGenerating(false)
    }
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(message)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
    toast.success('Copied!')
  }

  const selectedLead = leads.find(l => l.id === selectedId)

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">AI Outreach Generator</h1>
        <p className="text-sm text-gray-500 mt-1">Generate personalized sales proposals for any lead</p>
      </div>

      <div className="card p-6 space-y-4">
        {leads.length === 0 ? (
          <div className="text-center py-8">
            <Mail className="h-8 w-8 mx-auto text-gray-300 mb-2" />
            <p className="text-sm text-gray-400 mb-3">Load leads to get started</p>
            <button className="btn-primary" onClick={loadLeads} disabled={loading}>
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              Load Leads
            </button>
          </div>
        ) : (
          <>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Select Lead</label>
                <select className="select" value={selectedId} onChange={e => setSelectedId(e.target.value)}>
                  <option value="">Choose a lead...</option>
                  {leads.map(l => (
                    <option key={l.id} value={l.id}>
                      {l.business_name} — {l.industry} ({l.opportunity_score ?? '?'})
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Proposal Type</label>
                <select className="select" value={proposalType} onChange={e => setProposalType(e.target.value)}>
                  {PROPOSAL_TYPES.map(t => (
                    <option key={t} value={t}>
                      {t.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())}
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex items-end">
                <button className="btn-primary w-full" onClick={handleGenerate} disabled={generating || !selectedId}>
                  {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                  {generating ? 'Generating...' : 'Generate'}
                </button>
              </div>
            </div>

            {selectedLead && (
              <div className="bg-gray-50 rounded-lg p-3 text-sm text-gray-600">
                <strong>Target:</strong> {selectedLead.business_name} — {selectedLead.industry}, {[selectedLead.city, selectedLead.country].filter(Boolean).join(', ')}
                {selectedLead.website && <span> — <a href={selectedLead.website} target="_blank" className="text-primary-600 hover:underline">{selectedLead.website}</a></span>}
              </div>
            )}

            {message && (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-semibold text-gray-700">Generated Message</h3>
                  <button className="btn-secondary text-xs" onClick={handleCopy}>
                    {copied ? <Check className="h-3 w-3 text-green-600" /> : <Copy className="h-3 w-3" />}
                    {copied ? 'Copied' : 'Copy'}
                  </button>
                </div>
                <div className="bg-white border border-gray-200 rounded-lg p-4 text-sm text-gray-700 whitespace-pre-wrap leading-relaxed min-h-[120px]">
                  {message}
                </div>
              </div>
            )}
          </>
        )}
      </div>

      <div className="card p-6">
        <h3 className="text-sm font-semibold text-gray-700 mb-3">Proposal Types</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm text-gray-600">
          <div className="bg-gray-50 rounded-lg p-3">
            <strong className="text-gray-900">Website Redesign</strong>
            <p className="mt-1">Proposal for modern website design/redesign targeting businesses with outdated or no websites.</p>
          </div>
          <div className="bg-gray-50 rounded-lg p-3">
            <strong className="text-gray-900">AI Receptionist</strong>
            <p className="mt-1">Proposal for AI chatbot and automated call handling for businesses without 24/7 support.</p>
          </div>
          <div className="bg-gray-50 rounded-lg p-3">
            <strong className="text-gray-900">Automation</strong>
            <p className="mt-1">CRM automation, WhatsApp automation, and workflow optimization for manual-heavy businesses.</p>
          </div>
          <div className="bg-gray-50 rounded-lg p-3">
            <strong className="text-gray-900">Shopify Store</strong>
            <p className="mt-1">E-commerce proposal for businesses that need online ordering and product sales.</p>
          </div>
        </div>
      </div>
    </div>
  )
}
