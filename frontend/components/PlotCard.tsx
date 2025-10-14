'use client'

import { BookOpenIcon, TagIcon } from '@heroicons/react/24/outline'

interface Plot {
  id: string
  title: string
  description?: string
  status: string
  thematic_tags?: string[]
  color_code?: string
  created_at: string
  updated_at: string
}

interface PlotCardProps {
  plot: Plot
  compact?: boolean
}

export function PlotCard({ plot, compact = false }: PlotCardProps) {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
      case 'completed':
        return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200'
      case 'paused':
        return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200'
      case 'abandoned':
        return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
      default:
        return 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-200'
    }
  }

  if (compact) {
    return (
      <div className="flex items-center space-x-3 p-3 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 hover:shadow-md transition-shadow">
        <div className="flex-shrink-0">
          <div 
            className="w-10 h-10 rounded-full flex items-center justify-center"
            style={{ backgroundColor: plot.color_code || '#6366f1' }}
          >
            <BookOpenIcon className="h-6 w-6 text-white" />
          </div>
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
            {plot.title}
          </p>
          <div className="flex items-center space-x-2 mt-1">
            <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(plot.status)}`}>
              {plot.status}
            </span>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="plot-card">
      <div className="card-body">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-3">
            <div 
              className="w-12 h-12 rounded-full flex items-center justify-center"
              style={{ backgroundColor: plot.color_code || '#6366f1' }}
            >
              <BookOpenIcon className="h-8 w-8 text-white" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                {plot.title}
              </h3>
              <p className="text-sm text-gray-500 dark:text-gray-400">
                Created {new Date(plot.created_at).toLocaleDateString()}
              </p>
            </div>
          </div>
          <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(plot.status)}`}>
            {plot.status}
          </span>
        </div>

        {plot.description && (
          <p className="mt-3 text-sm text-gray-600 dark:text-gray-300 line-clamp-3">
            {plot.description}
          </p>
        )}

        {plot.thematic_tags && plot.thematic_tags.length > 0 && (
          <div className="mt-3">
            <div className="flex items-center space-x-1 mb-2">
              <TagIcon className="h-4 w-4 text-gray-400" />
              <span className="text-sm font-medium text-gray-900 dark:text-white">
                Themes
              </span>
            </div>
            <div className="flex flex-wrap gap-1">
              {plot.thematic_tags.slice(0, 4).map((tag, index) => (
                <span
                  key={index}
                  className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-purple-100 dark:bg-purple-900 text-purple-800 dark:text-purple-200"
                >
                  {tag}
                </span>
              ))}
              {plot.thematic_tags.length > 4 && (
                <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200">
                  +{plot.thematic_tags.length - 4} more
                </span>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}