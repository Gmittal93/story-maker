'use client'

import { useState } from 'react'
import { ClockIcon, PlusIcon, FilterIcon } from '@heroicons/react/24/outline'

export function TimelineView() {
  const [events] = useState([
    {
      id: '1',
      title: 'The Great War Begins',
      date: '2023-01-15',
      description: 'The conflict that would shape the world for generations to come.',
      importance: 0.9,
      participants: ['Character A', 'Character B'],
      plot: 'Main Plot'
    },
    {
      id: '2',
      title: 'The Discovery',
      date: '2023-02-20',
      description: 'A mysterious artifact is found in the ancient ruins.',
      importance: 0.7,
      participants: ['Character C'],
      plot: 'Subplot 1'
    },
    {
      id: '3',
      title: 'The Betrayal',
      date: '2023-03-10',
      description: 'A trusted ally reveals their true intentions.',
      importance: 0.8,
      participants: ['Character A', 'Character D'],
      plot: 'Main Plot'
    }
  ])

  const [selectedPlot, setSelectedPlot] = useState('all')

  const plots = ['all', 'Main Plot', 'Subplot 1', 'Subplot 2']

  const filteredEvents = selectedPlot === 'all' 
    ? events 
    : events.filter(event => event.plot === selectedPlot)

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Timeline</h1>
        <div className="flex items-center space-x-4">
          <div className="relative">
            <select
              value={selectedPlot}
              onChange={(e) => setSelectedPlot(e.target.value)}
              className="input pr-8"
            >
              {plots.map(plot => (
                <option key={plot} value={plot}>
                  {plot === 'all' ? 'All Plots' : plot}
                </option>
              ))}
            </select>
            <FilterIcon className="absolute right-2 top-2.5 h-4 w-4 text-gray-400 pointer-events-none" />
          </div>
          <button className="btn-primary">
            <PlusIcon className="h-5 w-5 mr-2" />
            Add Event
          </button>
        </div>
      </div>

      <div className="relative">
        <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-gray-200 dark:bg-gray-700"></div>
        
        <div className="space-y-8">
          {filteredEvents.map((event, index) => (
            <div key={event.id} className="relative flex items-start space-x-4">
              <div className="flex-shrink-0 w-8 h-8 bg-primary-500 rounded-full flex items-center justify-center relative z-10">
                <ClockIcon className="h-5 w-5 text-white" />
              </div>
              
              <div className="flex-1 min-w-0">
                <div className="card">
                  <div className="card-body">
                    <div className="flex items-start justify-between">
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                          {event.title}
                        </h3>
                        <p className="text-sm text-gray-500 dark:text-gray-400">
                          {new Date(event.date).toLocaleDateString()}
                        </p>
                      </div>
                      <div className="flex items-center space-x-2">
                        <span className="text-sm font-medium text-gray-500 dark:text-gray-400">
                          {Math.round(event.importance * 100)}% important
                        </span>
                        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-primary-100 dark:bg-primary-900 text-primary-800 dark:text-primary-200">
                          {event.plot}
                        </span>
                      </div>
                    </div>
                    
                    <p className="mt-2 text-sm text-gray-600 dark:text-gray-300">
                      {event.description}
                    </p>
                    
                    {event.participants.length > 0 && (
                      <div className="mt-3">
                        <h4 className="text-sm font-medium text-gray-900 dark:text-white mb-1">
                          Participants
                        </h4>
                        <div className="flex flex-wrap gap-1">
                          {event.participants.map((participant, idx) => (
                            <span
                              key={idx}
                              className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200"
                            >
                              {participant}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}