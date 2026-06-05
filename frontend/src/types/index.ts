export interface Lead {
  id: string
  business_name: string
  industry: string
  country: string | null
  city: string | null
  website: string | null
  website_status: string | null
  website_score: number | null
  opportunity_score: number | null
  public_email: string | null
  public_phone: string | null
  social_links: Record<string, string> | null
  google_business_url: string | null
  notes: string | null
  status: string
  source: string
  created_at: string
  updated_at: string
}

export interface LeadListResponse {
  total: number
  page: number
  page_size: number
  items: Lead[]
}

export interface WebsiteAudit {
  id: string
  lead_id: string
  website_exists: boolean
  ssl_valid: boolean
  mobile_responsive: boolean
  loading_speed_score: number
  modern_ui_score: number
  seo_score: number
  has_contact_form: boolean
  has_booking_system: boolean
  has_whatsapp: boolean
  has_chatbot: boolean
  has_online_ordering: boolean
  broken_links_count: number
  accessibility_score: number
  health_score: number
  modernity_score: number
  conversion_score: number
  recommendations: { category: string; priority: string; message: string }[] | null
  raw_page_title: string | null
  raw_meta_description: string | null
  ai_report: string | null
  audited_at: string
}

export interface AnalyticsSummary {
  total_leads: number
  high_opportunity: number
  no_website: number
  poor_website: number
  status_counts: Record<string, number>
}

export interface CountryStat {
  country: string
  count: number
}

export interface IndustryStat {
  industry: string
  count: number
}

export const INDUSTRIES = [
  'Restaurants', 'Cafes', 'Hotels', 'Resorts', 'Travel Agencies',
  'Dental Clinics', 'Gyms', 'Property Dealers', 'Local Services', 'Retail Stores',
] as const

export type Industry = typeof INDUSTRIES[number]

export const LEAD_STATUSES = ['new', 'contacted', 'interested', 'follow-up', 'closed'] as const
export type LeadStatus = typeof LEAD_STATUSES[number]

export const PROPOSAL_TYPES = ['redesign', 'ai_receptionist', 'automation', 'shopify'] as const
export type ProposalType = typeof PROPOSAL_TYPES[number]
