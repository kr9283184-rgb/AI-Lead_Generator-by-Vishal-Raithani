import axios from 'axios'
import type {
  Lead, LeadListResponse, WebsiteAudit, AnalyticsSummary,
  CountryStat, IndustryStat,
} from '@/types'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

// Leads
export async function getLeads(params?: Record<string, string | number | undefined>): Promise<LeadListResponse> {
  const clean = Object.fromEntries(Object.entries(params || {}).filter(([_, v]) => v !== undefined && v !== ''))
  const { data } = await api.get('/leads', { params: clean })
  return data
}

export async function getLead(id: string): Promise<Lead> {
  const { data } = await api.get(`/leads/${id}`)
  return data
}

export async function createLead(lead: Partial<Lead>): Promise<Lead> {
  const { data } = await api.post('/leads', lead)
  return data
}

export async function updateLead(id: string, updates: Partial<Lead>): Promise<Lead> {
  const { data } = await api.patch(`/leads/${id}`, updates)
  return data
}

export async function deleteLead(id: string): Promise<void> {
  await api.delete(`/leads/${id}`)
}

// Search / Discovery
export async function discoverBusinesses(params: {
  country: string
  city?: string
  industry: string
  keywords?: string
  max_results?: number
  discovery_method?: string
}): Promise<{ leads_found: number; job_id: string; status: string }> {
  const { data } = await api.post('/search/discover', params)
  return data
}

export async function vibeProspecting(params: {
  api_key: string
  prompt: string
  max_results?: number
}): Promise<Lead[]> {
  const { data } = await api.post('/search/vibe', params)
  return data
}

export async function getDiscoveryStatus(jobId: string): Promise<{
  job_id: string
  status: string
  leads_found: number
  leads_audited: number
  errors: string[]
}> {
  const { data } = await api.get(`/search/status/${jobId}`)
  return data
}

// Audit
export async function getAudit(leadId: string): Promise<WebsiteAudit> {
  const { data } = await api.get(`/leads/${leadId}/audit`)
  return data
}

export async function triggerAudit(leadId: string): Promise<{ lead_id: string; status: string; message: string }> {
  const { data } = await api.post(`/leads/${leadId}/audit`)
  return data
}

// Analytics
export async function getAnalyticsSummary(): Promise<AnalyticsSummary> {
  const { data } = await api.get('/analytics/summary')
  return data
}

export async function getLeadsByCountry(): Promise<CountryStat[]> {
  const { data } = await api.get('/analytics/by-country')
  return data
}

export async function getLeadsByIndustry(): Promise<IndustryStat[]> {
  const { data } = await api.get('/analytics/by-industry')
  return data
}

// Export
export function getExportUrl(format: 'csv' | 'xlsx', params?: Record<string, string>): string {
  const searchParams = new URLSearchParams(params || {})
  return `/api/v1/export/${format}?${searchParams.toString()}`
}

// Outreach
export async function generateOutreach(leadId: string, proposalType: string, tone = 'professional'): Promise<{ message: string; proposal_type: string; lead_id: string }> {
  const { data } = await api.post('/outreach/generate', { lead_id: leadId, proposal_type: proposalType, tone })
  return data
}

export async function getOutreachHistory(leadId: string): Promise<{ id: string; proposal_type: string; message: string; created_at: string }[]> {
  const { data } = await api.get(`/outreach/${leadId}`)
  return data
}
