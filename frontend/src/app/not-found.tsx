import Link from 'next/link'

export default function NotFound() {
  return (
    <div className="flex flex-col items-center justify-center h-64 text-gray-500 gap-4">
      <p className="text-lg">Page not found</p>
      <Link href="/" className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-sm">
        Go to Dashboard
      </Link>
    </div>
  )
}
