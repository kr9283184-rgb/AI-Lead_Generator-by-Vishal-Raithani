'use client'

import { Download } from 'lucide-react'
import { getExportUrl } from '@/lib/api'

interface Props {
  filters?: Record<string, string>
}

export default function ExportButtons({ filters }: Props) {
  const handleExport = (format: 'csv' | 'xlsx') => {
    const url = getExportUrl(format, filters)
    window.open(url, '_blank')
  }

  return (
    <div className="flex gap-2">
      <button onClick={() => handleExport('csv')} className="btn-secondary text-xs">
        <Download className="h-4 w-4" /> CSV
      </button>
      <button onClick={() => handleExport('xlsx')} className="btn-secondary text-xs">
        <Download className="h-4 w-4" /> Excel
      </button>
    </div>
  )
}
