'use client'

export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <div className="flex flex-col items-center justify-center h-64 text-gray-500 gap-4">
      <p className="text-lg">Something went wrong</p>
      <p className="text-sm text-gray-400">{error.message}</p>
      <button onClick={reset} className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-sm">
        Try again
      </button>
    </div>
  )
}
