interface Props {
  score: number
  label: string
  size?: 'sm' | 'md'
}

export default function ScoreGauge({ score, label, size = 'md' }: Props) {
  const color = score >= 80 ? 'text-green-600' : score >= 60 ? 'text-yellow-600' : score >= 40 ? 'text-orange-600' : 'text-red-600'
  const bg = score >= 80 ? 'bg-green-100' : score >= 60 ? 'bg-yellow-100' : score >= 40 ? 'bg-orange-100' : 'bg-red-100'
  const dim = size === 'sm' ? 'h-12 w-12 text-sm' : 'h-16 w-16 text-lg'

  return (
    <div className="flex flex-col items-center gap-1">
      <div className={`${dim} ${bg} rounded-full flex items-center justify-center font-bold ${color}`}>
        {score}
      </div>
      <span className="text-xs text-gray-500 font-medium">{label}</span>
    </div>
  )
}
