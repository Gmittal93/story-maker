'use client'

import { useState } from 'react'
import { UserIcon, HeartIcon, StarIcon } from '@heroicons/react/24/outline'
import { HeartIcon as HeartSolidIcon, StarIcon as StarSolidIcon } from '@heroicons/react/24/solid'

interface Character {
  id: string
  name: string
  description?: string
  personality_traits?: string[]
  motivations?: string[]
  appearance?: string
  background?: string
  created_at: string
  updated_at: string
}

interface CharacterCardProps {
  character: Character
  compact?: boolean
}

export function CharacterCard({ character, compact = false }: CharacterCardProps) {
  const [isFavorite, setIsFavorite] = useState(false)
  const [isStarred, setIsStarred] = useState(false)

  const handleFavorite = (e: React.MouseEvent) => {
    e.stopPropagation()
    setIsFavorite(!isFavorite)
  }

  const handleStar = (e: React.MouseEvent) => {
    e.stopPropagation()
    setIsStarred(!isStarred)
  }

  if (compact) {
    return (
      <div className="flex items-center space-x-3 p-3 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 hover:shadow-md transition-shadow">
        <div className="flex-shrink-0">
          <div className="w-10 h-10 bg-primary-100 dark:bg-primary-900 rounded-full flex items-center justify-center">
            <UserIcon className="h-6 w-6 text-primary-600 dark:text-primary-400" />
          </div>
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
            {character.name}
          </p>
          {character.description && (
            <p className="text-sm text-gray-500 dark:text-gray-400 truncate">
              {character.description}
            </p>
          )}
        </div>
        <div className="flex items-center space-x-1">
          <button
            onClick={handleFavorite}
            className="p-1 text-gray-400 hover:text-red-500 transition-colors"
          >
            {isFavorite ? (
              <HeartSolidIcon className="h-4 w-4 text-red-500" />
            ) : (
              <HeartIcon className="h-4 w-4" />
            )}
          </button>
          <button
            onClick={handleStar}
            className="p-1 text-gray-400 hover:text-yellow-500 transition-colors"
          >
            {isStarred ? (
              <StarSolidIcon className="h-4 w-4 text-yellow-500" />
            ) : (
              <StarIcon className="h-4 w-4" />
            )}
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="character-card">
      <div className="card-body">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-12 h-12 bg-primary-100 dark:bg-primary-900 rounded-full flex items-center justify-center">
              <UserIcon className="h-8 w-8 text-primary-600 dark:text-primary-400" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                {character.name}
              </h3>
              <p className="text-sm text-gray-500 dark:text-gray-400">
                Created {new Date(character.created_at).toLocaleDateString()}
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-1">
            <button
              onClick={handleFavorite}
              className="p-2 text-gray-400 hover:text-red-500 transition-colors"
            >
              {isFavorite ? (
                <HeartSolidIcon className="h-5 w-5 text-red-500" />
              ) : (
                <HeartIcon className="h-5 w-5" />
              )}
            </button>
            <button
              onClick={handleStar}
              className="p-2 text-gray-400 hover:text-yellow-500 transition-colors"
            >
              {isStarred ? (
                <StarSolidIcon className="h-5 w-5 text-yellow-500" />
              ) : (
                <StarIcon className="h-5 w-5" />
              )}
            </button>
          </div>
        </div>

        {character.description && (
          <p className="mt-3 text-sm text-gray-600 dark:text-gray-300 line-clamp-3">
            {character.description}
          </p>
        )}

        {character.personality_traits && character.personality_traits.length > 0 && (
          <div className="mt-3">
            <h4 className="text-sm font-medium text-gray-900 dark:text-white mb-2">
              Personality Traits
            </h4>
            <div className="flex flex-wrap gap-1">
              {character.personality_traits.slice(0, 3).map((trait, index) => (
                <span
                  key={index}
                  className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-primary-100 dark:bg-primary-900 text-primary-800 dark:text-primary-200"
                >
                  {trait}
                </span>
              ))}
              {character.personality_traits.length > 3 && (
                <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200">
                  +{character.personality_traits.length - 3} more
                </span>
              )}
            </div>
          </div>
        )}

        {character.motivations && character.motivations.length > 0 && (
          <div className="mt-3">
            <h4 className="text-sm font-medium text-gray-900 dark:text-white mb-2">
              Motivations
            </h4>
            <div className="flex flex-wrap gap-1">
              {character.motivations.slice(0, 2).map((motivation, index) => (
                <span
                  key={index}
                  className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200"
                >
                  {motivation}
                </span>
              ))}
              {character.motivations.length > 2 && (
                <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200">
                  +{character.motivations.length - 2} more
                </span>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}