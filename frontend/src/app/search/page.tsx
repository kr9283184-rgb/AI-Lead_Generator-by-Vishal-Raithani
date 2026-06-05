'use client'

import { useState } from 'react'
import { Search, Loader2, Zap, Key, MapPin } from 'lucide-react'
import { INDUSTRIES } from '@/types'
import { discoverBusinesses, getDiscoveryStatus, vibeProspecting } from '@/lib/api'
import toast from 'react-hot-toast'

const DISCOVERY_METHODS = [
  { value: 'scraper', label: 'Playwright Scraper (Browser)', description: 'Scrapes Google Maps via browser automation' },
  { value: 'google_places', label: 'Google Places API', description: 'Uses Google Places API (requires API key)' },
  { value: 'vibe_prospecting', label: 'Vibe Prospecting', description: 'Find leads using Vibe Prospecting AI' },
] as const

export default function SearchPage() {
  const [country, setCountry] = useState('')
  const [city, setCity] = useState('')
  const [industry, setIndustry] = useState('')
  const [keywords, setKeywords] = useState('')
  const [maxResults, setMaxResults] = useState(50)
  const [discoveryMethod, setDiscoveryMethod] = useState('scraper')
  const [loading, setLoading] = useState(false)
  const [jobId, setJobId] = useState<string | null>(null)
  const [status, setStatus] = useState<string | null>(null)

  const [vibeApiKey, setVibeApiKey] = useState('')
  const [vibePrompt, setVibePrompt] = useState('')
  const [googleApiKey, setGoogleApiKey] = useState('')

  const isVibe = discoveryMethod === 'vibe_prospecting'
  const isGooglePlaces = discoveryMethod === 'google_places'

  const handleSearch = async () => {
    if (isVibe) {
      if (!vibeApiKey) {
        toast.error('Vibe Prospecting API key is required')
        return
      }
      if (!vibePrompt) {
        toast.error('Please describe what type of leads you need')
        return
      }
      setLoading(true)
      setStatus('Searching Vibe Prospecting...')
      try {
        const leads = await vibeProspecting({ api_key: vibeApiKey, prompt: vibePrompt, max_results: maxResults })
        toast.success(`Found ${leads.length} leads from Vibe Prospecting`)
        setStatus(`Completed — ${leads.length} leads saved`)
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : 'Unknown error'
        toast.error(`Vibe Prospecting failed: ${msg}`)
        setStatus(null)
      } finally {
        setLoading(false)
      }
      return
    }

    if (!country || !industry) {
      toast.error('Country and Industry are required')
      return
    }
    if (isGooglePlaces && !googleApiKey) {
      toast.error('Google Places API key is required')
      return
    }
    setLoading(true)
    setJobId(null)
    setStatus('Starting discovery...')
    try {
      const result = await discoverBusinesses({
        country, city, industry, keywords: keywords || undefined,
        max_results: maxResults, discovery_method: discoveryMethod,
        api_key: isGooglePlaces ? googleApiKey : undefined,
      })
      setJobId(result.job_id)
      setStatus('Queued...')
      toast.success(`Discovery queued (${result.job_id.slice(0, 8)}...)`)
      pollStatus(result.job_id)
    } catch {
      toast.error('Failed to start discovery')
      setLoading(false)
      setStatus(null)
    }
  }

  const pollStatus = async (id: string) => {
    const interval = setInterval(async () => {
      try {
        const result = await getDiscoveryStatus(id)
        setStatus(result.status)
        if (result.status === 'completed' || result.status === 'SUCCESS') {
          clearInterval(interval)
          setLoading(false)
          toast.success(`Found ${result.leads_found} leads, ${result.leads_audited} audited`)
        } else if (result.status === 'FAILURE') {
          clearInterval(interval)
          setLoading(false)
          toast.error('Discovery failed')
        }
      } catch {
        clearInterval(interval)
        setLoading(false)
      }
    }, 2000)
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Business Discovery</h1>
        <p className="text-sm text-gray-500 mt-1">Search for businesses worldwide that match your target criteria</p>
      </div>

      <div className="card p-6 space-y-4">
        {!isVibe && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Country *</label>
              <input className="input" placeholder="e.g. United States" value={country} onChange={e => setCountry(e.target.value)} />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">City</label>
              <input className="input" placeholder="e.g. New York" value={city} onChange={e => setCity(e.target.value)} />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Industry *</label>
              <select className="select" value={industry} onChange={e => setIndustry(e.target.value)}>
                <option value="">Select industry...</option>
                {INDUSTRIES.map(ind => (
                  <option key={ind} value={ind}>{ind}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Keywords (optional)</label>
              <input className="input" placeholder="e.g. pizza, luxury, spa" value={keywords} onChange={e => setKeywords(e.target.value)} />
            </div>
          </div>
        )}

        {isGooglePlaces && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1 flex items-center gap-1.5">
              <MapPin className="h-4 w-4" /> Google Places API Key *
            </label>
            <input
              className="input font-mono"
              type="password"
              placeholder="Enter your Google Places API key"
              value={googleApiKey}
              onChange={e => setGoogleApiKey(e.target.value)}
            />
            <p className="text-xs text-gray-400 mt-1">Requires Places API enabled in your Google Cloud project</p>
          </div>
        )}

        {isVibe && (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1 flex items-center gap-1.5">
                <Key className="h-4 w-4" /> Vibe Prospecting API Key *
              </label>
              <input
                className="input font-mono"
                type="password"
                placeholder="Enter your Vibe Prospecting API key"
                value={vibeApiKey}
                onChange={e => setVibeApiKey(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1 flex items-center gap-1.5">
                <Zap className="h-4 w-4" /> What leads do you need? *
              </label>
              <textarea
                className="input min-h-[100px] resize-y"
                placeholder="e.g. Find me restaurants in New York City that have outdated websites and no online ordering system"
                value={vibePrompt}
                onChange={e => setVibePrompt(e.target.value)}
              />
              <p className="text-xs text-gray-400 mt-1">Describe your ideal leads in natural language</p>
            </div>
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Discovery Method</label>
          <div className="flex gap-4">
            {DISCOVERY_METHODS.map(m => (
              <label key={m.value} className={`flex-1 cursor-pointer rounded-lg border p-3 transition-colors ${discoveryMethod === m.value ? 'border-blue-500 bg-blue-50' : 'border-gray-200 hover:border-gray-300'}`}>
                <input type="radio" name="discovery_method" value={m.value} checked={discoveryMethod === m.value} onChange={e => { setDiscoveryMethod(e.target.value); setJobId(null); setStatus(null) }} className="sr-only" />
                <div className="text-sm font-medium text-gray-900">{m.label}</div>
                <div className="text-xs text-gray-500 mt-0.5">{m.description}</div>
              </label>
            ))}
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Max Results</label>
            <select className="select w-28" value={maxResults} onChange={e => setMaxResults(Number(e.target.value))}>
              <option value={25}>25</option>
              <option value={50}>50</option>
              <option value={100}>100</option>
              <option value={200}>200</option>
            </select>
          </div>
          <button className="btn-primary mt-5" onClick={handleSearch} disabled={loading}>
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />}
            {loading ? (isVibe ? 'Searching...' : 'Discovering...') : isVibe ? 'Search with Vibe Prospecting' : 'Discover Businesses'}
          </button>
        </div>

        {status && (
          <div className="bg-gray-50 rounded-lg p-3 text-sm">
            <span className="font-medium">Status:</span> {status}
            {jobId && <span className="text-gray-400 ml-2">(Job: {jobId})</span>}
          </div>
        )}
      </div>

      <div className="card p-6">
        <h3 className="text-sm font-semibold text-gray-700 mb-3">How Discovery Works</h3>
        <ol className="text-sm text-gray-600 space-y-2 list-decimal list-inside">
          <li><strong>Playwright Scraper:</strong> Opens Google Maps in a browser, searches for your query, scrolls through listings, and extracts business details from each profile page</li>
          <li><strong>Google Places API:</strong> Uses the Google Places Text Search + Place Details APIs for structured, faster results (requires a Google Cloud API key with Places API enabled)</li>
          <li><strong>Vibe Prospecting:</strong> Uses AI-powered search to find leads matching your natural language description. Enter your Vibe Prospecting API key and describe your ideal leads</li>
          <li>Each discovered business is saved as a lead</li>
          <li>We automatically analyze each business website (if available)</li>
          <li>Opportunity scores and AI reports are generated</li>
          <li>Results appear in Leads and Audits sections</li>
        </ol>
      </div>
    </div>
  )
}
