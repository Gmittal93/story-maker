'use client'

import { ClockIcon, MapPinIcon, UserGroupIcon } from '@heroicons/react/24/outline'

interface Event {
  id: string
  title: string
  summary?: string
  description?: string
  event_time?: string
  importance_score: number
  word_count: number
  created_at: string
  updated_at: string
}

interface EventCardProps {
  event: Event
  compact?: boolean
}

export function EventCard({ event, compact = false }: EventCardProps) {
  const formatDate = (dateString?: string) => {
    if (!dateString) return 'No date set'
    return new Date(dateString).toLocaleDateString()
  }

  const getImportanceColor = (score: number) => {
    if (score >= 0.8) return 'text-red-600 dark:text-red-400'
    if (score >= 0.6) return 'text-orange-600 dark:text-orange-400'
    if (score >= 0.4) return 'text-yellow-600 dark:text-yellow-400'
    return 'text-green-600 dark:text-green-400'
  }

  if (compact) {
    return (
      <div className="flex items-center space-x-3 p-3 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 hover:shadow-md transition-shadow">
        <div className="flex-shrink-0">
          <div className="w-10 h-10 bg-green-100 dark:bg-green-900 rounded-full flex items-center justify-center">
            <ClockIcon className="h-6 w-6 text-green-600 dark:text-green-400" />
          </div>
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
            {event.title}
          </p>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            {formatDate(event.event_time)}
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <span className={`text-xs font-medium ${getImportanceColor(event.importance_score)}`}>
            {Math.round(event.importance_score * 100)}%
          </span>
        </div>
      </div>
    )
  }

  return (
    <div className="event-card">
      <div className="card-body">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-12 h-12 bg-green-100 dark:bg-green-900 rounded-full flex items-center justify-center">
              <ClockIcon className="h-8 w-8 text-green-600 dark:text-green-400" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                {event.title}
              </h3>
              <p className="text-sm text-gray-500 dark:text-gray-400">
                {formatDate(event.event_time)}
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <span className={`text-sm font-medium ${getImportanceColor(event.importance_score)}`}>
              {Math.round(event.importance_score * 100)}% important
            </span>
          </div>
        </div>

        {event.summary && (
          <p className="mt-3 text-sm text-gray-600 dark:text-gray-300 line-clamp-3">
            {event.summary}
          </p>
        )}

        <div className="mt-4 flex items-center justify-between text-sm text-gray-500 dark:text-gray-400">
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-1">
              <UserGroupIcon className="h-4 w-4" />
              <span>0 participants</span>
            </div>
            <div className="flex items-center space-x-1">
              <MapPinIcon className="h-4 w-4" />
              <span>No location</span>
            </div>
          </div>
          <div className="text-xs">
            {event.word_count} words
          </div>
        </div>
      </div>
    </div>
  )
}