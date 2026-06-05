interface Props {
  status: string
}

const statusStyles: Record<string, string> = {
  new: 'badge-blue',
  contacted: 'badge-yellow',
  interested: 'badge-green',
  'follow-up': 'badge-yellow',
  closed: 'badge-gray',
}

export default function StatusBadge({ status }: Props) {
  const style = statusStyles[status] || 'badge-gray'
  return <span className={style}>{status}</span>
}
