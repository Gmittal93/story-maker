'use client'

import { MapPinIcon, GlobeAltIcon } from '@heroicons/react/24/outline'

interface Place {
  id: string
  name: string
  category?: string
  description?: string
  geography?: string
  world_region?: string
  coordinates?: {
    x: number
    y: number
  }
  created_at: string
  updated_at: string
}

interface PlaceCardProps {
  place: Place
  compact?: boolean
}

export function PlaceCard({ place, compact = false }: PlaceCardProps) {
  if (compact) {
    return (
      <div className="flex items-center space-x-3 p-3 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 hover:shadow-md transition-shadow">
        <div className="flex-shrink-0">
          <div className="w-10 h-10 bg-orange-100 dark:bg-orange-900 rounded-full flex items-center justify-center">
            <MapPinIcon className="h-6 w-6 text-orange-600 dark:text-orange-400" />
          </div>
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
            {place.name}
          </p>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            {place.category || 'No category'}
          </p>
        </div>
        {place.world_region && (
          <div className="text-xs text-gray-500 dark:text-gray-400">
            {place.world_region}
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="place-card">
      <div className="card-body">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-12 h-12 bg-orange-100 dark:bg-orange-900 rounded-full flex items-center justify-center">
              <MapPinIcon className="h-8 w-8 text-orange-600 dark:text-orange-400" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                {place.name}
              </h3>
              <p className="text-sm text-gray-500 dark:text-gray-400">
                {place.category || 'No category'}
              </p>
            </div>
          </div>
          {place.world_region && (
            <div className="flex items-center space-x-1 text-sm text-gray-500 dark:text-gray-400">
              <GlobeAltIcon className="h-4 w-4" />
              <span>{place.world_region}</span>
            </div>
          )}
        </div>

        {place.description && (
          <p className="mt-3 text-sm text-gray-600 dark:text-gray-300 line-clamp-3">
            {place.description}
          </p>
        )}

        {place.geography && (
          <div className="mt-3">
            <h4 className="text-sm font-medium text-gray-900 dark:text-white mb-1">
              Geography
            </h4>
            <p className="text-sm text-gray-600 dark:text-gray-300 line-clamp-2">
              {place.geography}
            </p>
          </div>
        )}

        {place.coordinates && (
          <div className="mt-3 text-xs text-gray-500 dark:text-gray-400">
            Coordinates: {place.coordinates.x.toFixed(2)}, {place.coordinates.y.toFixed(2)}
          </div>
        )}
      </div>
    </div>
  )
}