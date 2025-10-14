'use client'

import { 
  HomeIcon, 
  UsersIcon, 
  ClockIcon, 
  BookOpenIcon, 
  MapIcon,
  ChartBarIcon,
  Cog6ToothIcon
} from '@heroicons/react/24/outline'

interface SidebarProps {
  activeView: string
  onViewChange: (view: string) => void
}

const navigation = [
  { name: 'Dashboard', view: 'dashboard', icon: HomeIcon },
  { name: 'Characters', view: 'characters', icon: UsersIcon },
  { name: 'Events', view: 'events', icon: ClockIcon },
  { name: 'Timeline', view: 'timeline', icon: ChartBarIcon },
  { name: 'Plots', view: 'plots', icon: BookOpenIcon },
  { name: 'Places', view: 'places', icon: MapIcon },
  { name: 'World Map', view: 'map', icon: MapIcon },
]

export function Sidebar({ activeView, onViewChange }: SidebarProps) {
  return (
    <div className="sidebar h-screen sticky top-0">
      <div className="p-6">
        <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-6">
          Navigation
        </h2>
        
        <nav className="space-y-2">
          {navigation.map((item) => {
            const Icon = item.icon
            const isActive = activeView === item.view
            
            return (
              <button
                key={item.name}
                onClick={() => onViewChange(item.view)}
                className={`nav-link w-full text-left ${
                  isActive ? 'active' : ''
                }`}
              >
                <Icon className="h-5 w-5 mr-3" />
                {item.name}
              </button>
            )
          })}
        </nav>
      </div>
      
      <div className="absolute bottom-0 left-0 right-0 p-6 border-t border-gray-200 dark:border-gray-700">
        <button className="nav-link w-full text-left">
          <Cog6ToothIcon className="h-5 w-5 mr-3" />
          Settings
        </button>
      </div>
    </div>
  )
}