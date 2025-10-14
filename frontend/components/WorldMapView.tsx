'use client'

import { useState } from 'react'
import { MapIcon, PlusIcon, MagnifyingGlassIcon } from '@heroicons/react/24/outline'

export function WorldMapView() {
  const [mapType, setMapType] = useState<'image' | 'coordinate' | 'generated'>('coordinate')
  const [searchQuery, setSearchQuery] = useState('')

  const places = [
    { id: '1', name: 'Capital City', x: 300, y: 200, type: 'city' },
    { id: '2', name: 'Ancient Forest', x: 150, y: 300, type: 'forest' },
    { id: '3', name: 'Mountain Peak', x: 400, y: 100, type: 'mountain' },
    { id: '4', name: 'Desert Oasis', x: 500, y: 350, type: 'desert' },
    { id: '5', name: 'Coastal Town', x: 100, y: 150, type: 'town' }
  ]

  const filteredPlaces = searchQuery 
    ? places.filter(place => place.name.toLowerCase().includes(searchQuery.toLowerCase()))
    : places

  const getPlaceColor = (type: string) => {
    switch (type) {
      case 'city': return 'bg-blue-500'
      case 'forest': return 'bg-green-500'
      case 'mountain': return 'bg-gray-500'
      case 'desert': return 'bg-yellow-500'
      case 'town': return 'bg-purple-500'
      default: return 'bg-gray-400'
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">World Map</h1>
        <div className="flex items-center space-x-4">
          <div className="relative">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search places..."
              className="input pl-10 w-64"
            />
            <MagnifyingGlassIcon className="absolute left-3 top-2.5 h-4 w-4 text-gray-400" />
          </div>
          <select
            value={mapType}
            onChange={(e) => setMapType(e.target.value as any)}
            className="input"
          >
            <option value="coordinate">Coordinate Map</option>
            <option value="image">Image Map</option>
            <option value="generated">Generated Map</option>
          </select>
          <button className="btn-primary">
            <PlusIcon className="h-5 w-5 mr-2" />
            Add Place
          </button>
        </div>
      </div>

      <div className="card">
        <div className="card-body p-0">
          <div className="relative bg-gray-100 dark:bg-gray-800 rounded-lg overflow-hidden" style={{ height: '600px' }}>
            {/* Map Container */}
            <div className="relative w-full h-full">
              {/* Background Grid */}
              <div className="absolute inset-0 opacity-20">
                <svg width="100%" height="100%" className="w-full h-full">
                  <defs>
                    <pattern id="grid" width="50" height="50" patternUnits="userSpaceOnUse">
                      <path d="M 50 0 L 0 0 0 50" fill="none" stroke="currentColor" strokeWidth="1"/>
                    </pattern>
                  </defs>
                  <rect width="100%" height="100%" fill="url(#grid)" />
                </svg>
              </div>

              {/* Places */}
              {filteredPlaces.map((place) => (
                <div
                  key={place.id}
                  className="absolute transform -translate-x-1/2 -translate-y-1/2 group cursor-pointer"
                  style={{ left: `${place.x}px`, top: `${place.y}px` }}
                >
                  <div className={`w-4 h-4 rounded-full ${getPlaceColor(place.type)} shadow-lg group-hover:scale-125 transition-transform`} />
                  
                  {/* Tooltip */}
                  <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-2 py-1 bg-gray-900 text-white text-xs rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap">
                    {place.name}
                    <div className="absolute top-full left-1/2 transform -translate-x-1/2 w-0 h-0 border-l-4 border-r-4 border-t-4 border-transparent border-t-gray-900" />
                  </div>
                </div>
              ))}

              {/* Legend */}
              <div className="absolute top-4 right-4 bg-white dark:bg-gray-800 rounded-lg shadow-lg p-4">
                <h3 className="text-sm font-medium text-gray-900 dark:text-white mb-2">Legend</h3>
                <div className="space-y-1">
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-blue-500 rounded-full" />
                    <span className="text-xs text-gray-600 dark:text-gray-400">Cities</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-green-500 rounded-full" />
                    <span className="text-xs text-gray-600 dark:text-gray-400">Forests</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-gray-500 rounded-full" />
                    <span className="text-xs text-gray-600 dark:text-gray-400">Mountains</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-yellow-500 rounded-full" />
                    <span className="text-xs text-gray-600 dark:text-gray-400">Deserts</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-purple-500 rounded-full" />
                    <span className="text-xs text-gray-600 dark:text-gray-400">Towns</span>
                  </div>
                </div>
              </div>

              {/* Map Type Indicator */}
              <div className="absolute bottom-4 left-4 bg-white dark:bg-gray-800 rounded-lg shadow-lg p-2">
                <div className="flex items-center space-x-2">
                  <MapIcon className="h-4 w-4 text-gray-500" />
                  <span className="text-xs text-gray-600 dark:text-gray-400 capitalize">
                    {mapType} Map
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Places List */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredPlaces.map((place) => (
          <div key={place.id} className="card">
            <div className="card-body">
              <div className="flex items-center space-x-3">
                <div className={`w-4 h-4 rounded-full ${getPlaceColor(place.type)}`} />
                <div>
                  <h3 className="text-sm font-medium text-gray-900 dark:text-white">
                    {place.name}
                  </h3>
                  <p className="text-xs text-gray-500 dark:text-gray-400 capitalize">
                    {place.type}
                  </p>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}