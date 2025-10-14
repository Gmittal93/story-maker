'use client'

import { useState, useEffect } from 'react'
import { useQuery } from 'react-query'
import { PlusIcon, BookOpenIcon, UsersIcon, MapIcon, ClockIcon } from '@heroicons/react/24/outline'
import { CharacterCard } from '@/components/CharacterCard'
import { EventCard } from '@/components/EventCard'
import { PlotCard } from '@/components/PlotCard'
import { PlaceCard } from '@/components/PlaceCard'
import { TimelineView } from '@/components/TimelineView'
import { WorldMapView } from '@/components/WorldMapView'
import { SearchBar } from '@/components/SearchBar'
import { Sidebar } from '@/components/Sidebar'
import { Header } from '@/components/Header'
import { api } from '@/lib/api'

export default function HomePage() {
  const [activeView, setActiveView] = useState<'dashboard' | 'characters' | 'events' | 'timeline' | 'map' | 'plots' | 'places'>('dashboard')
  const [searchQuery, setSearchQuery] = useState('')

  // Fetch data based on active view
  const { data: characters, isLoading: charactersLoading } = useQuery(
    ['characters', searchQuery],
    () => api.characters.list({ search: searchQuery }),
    { enabled: activeView === 'characters' || activeView === 'dashboard' }
  )

  const { data: events, isLoading: eventsLoading } = useQuery(
    ['events', searchQuery],
    () => api.events.list({ search: searchQuery }),
    { enabled: activeView === 'events' || activeView === 'dashboard' }
  )

  const { data: plots, isLoading: plotsLoading } = useQuery(
    ['plots', searchQuery],
    () => api.plots.list({ search: searchQuery }),
    { enabled: activeView === 'plots' || activeView === 'dashboard' }
  )

  const { data: places, isLoading: placesLoading } = useQuery(
    ['places', searchQuery],
    () => api.places.list({ search: searchQuery }),
    { enabled: activeView === 'places' || activeView === 'dashboard' }
  )

  const renderDashboard = () => (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card">
          <div className="card-body">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <UsersIcon className="h-8 w-8 text-primary-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Characters</p>
                <p className="text-2xl font-semibold text-gray-900 dark:text-white">
                  {characters?.length || 0}
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-body">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <ClockIcon className="h-8 w-8 text-green-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Events</p>
                <p className="text-2xl font-semibold text-gray-900 dark:text-white">
                  {events?.length || 0}
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-body">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <BookOpenIcon className="h-8 w-8 text-purple-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Plots</p>
                <p className="text-2xl font-semibold text-gray-900 dark:text-white">
                  {plots?.length || 0}
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-body">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <MapIcon className="h-8 w-8 text-orange-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Places</p>
                <p className="text-2xl font-semibold text-gray-900 dark:text-white">
                  {places?.length || 0}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-medium text-gray-900 dark:text-white">Recent Characters</h3>
          </div>
          <div className="card-body">
            <div className="space-y-4">
              {charactersLoading ? (
                <div className="space-y-3">
                  {[...Array(3)].map((_, i) => (
                    <div key={i} className="shimmer h-16 rounded-lg" />
                  ))}
                </div>
              ) : characters?.slice(0, 3).map((character) => (
                <CharacterCard key={character.id} character={character} compact />
              ))}
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-medium text-gray-900 dark:text-white">Recent Events</h3>
          </div>
          <div className="card-body">
            <div className="space-y-4">
              {eventsLoading ? (
                <div className="space-y-3">
                  {[...Array(3)].map((_, i) => (
                    <div key={i} className="shimmer h-16 rounded-lg" />
                  ))}
                </div>
              ) : events?.slice(0, 3).map((event) => (
                <EventCard key={event.id} event={event} compact />
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )

  const renderCharacters = () => (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Characters</h1>
        <button className="btn-primary">
          <PlusIcon className="h-5 w-5 mr-2" />
          Add Character
        </button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {charactersLoading ? (
          [...Array(6)].map((_, i) => (
            <div key={i} className="shimmer h-48 rounded-lg" />
          ))
        ) : characters?.map((character) => (
          <CharacterCard key={character.id} character={character} />
        ))}
      </div>
    </div>
  )

  const renderEvents = () => (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Events</h1>
        <button className="btn-primary">
          <PlusIcon className="h-5 w-5 mr-2" />
          Add Event
        </button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {eventsLoading ? (
          [...Array(6)].map((_, i) => (
            <div key={i} className="shimmer h-48 rounded-lg" />
          ))
        ) : events?.map((event) => (
          <EventCard key={event.id} event={event} />
        ))}
      </div>
    </div>
  )

  const renderPlots = () => (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Plots</h1>
        <button className="btn-primary">
          <PlusIcon className="h-5 w-5 mr-2" />
          Add Plot
        </button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {plotsLoading ? (
          [...Array(6)].map((_, i) => (
            <div key={i} className="shimmer h-48 rounded-lg" />
          ))
        ) : plots?.map((plot) => (
          <PlotCard key={plot.id} plot={plot} />
        ))}
      </div>
    </div>
  )

  const renderPlaces = () => (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Places</h1>
        <button className="btn-primary">
          <PlusIcon className="h-5 w-5 mr-2" />
          Add Place
        </button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {placesLoading ? (
          [...Array(6)].map((_, i) => (
            <div key={i} className="shimmer h-48 rounded-lg" />
          ))
        ) : places?.map((place) => (
          <PlaceCard key={place.id} place={place} />
        ))}
      </div>
    </div>
  )

  const renderContent = () => {
    switch (activeView) {
      case 'dashboard':
        return renderDashboard()
      case 'characters':
        return renderCharacters()
      case 'events':
        return renderEvents()
      case 'timeline':
        return <TimelineView />
      case 'map':
        return <WorldMapView />
      case 'plots':
        return renderPlots()
      case 'places':
        return renderPlaces()
      default:
        return renderDashboard()
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <div className="flex">
        <Sidebar activeView={activeView} onViewChange={setActiveView} />
        
        <div className="flex-1 flex flex-col">
          <Header onSearch={setSearchQuery} />
          
          <main className="flex-1 p-6">
            {renderContent()}
          </main>
        </div>
      </div>
    </div>
  )
}