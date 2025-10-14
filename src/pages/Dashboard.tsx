import React from 'react';
import { Link } from 'react-router-dom';
import { 
  Users, 
  Calendar, 
  FileText, 
  GitBranch, 
  TrendingUp,
  Clock,
  BookOpen,
  Plus
} from 'lucide-react';
import { useStore } from '../store/useStore';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const Dashboard: React.FC = () => {
  const { 
    characters, 
    events, 
    chapters, 
    plots, 
    wordCountStats,
    getFilteredCharacters,
    getFilteredEvents,
    getFilteredChapters,
    getFilteredPlots
  } = useStore();

  const filteredCharacters = getFilteredCharacters();
  const filteredEvents = getFilteredEvents();
  const filteredChapters = getFilteredChapters();
  const filteredPlots = getFilteredPlots();

  // Prepare data for charts
  const wordCountData = Object.entries(wordCountStats.daily)
    .map(([date, count]) => ({ date, words: count }))
    .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
    .slice(-30); // Last 30 days

  const characterRoleData = [
    { name: 'Protagonists', value: characters.filter(c => c.role === 'protagonist').length, color: '#3b82f6' },
    { name: 'Antagonists', value: characters.filter(c => c.role === 'antagonist').length, color: '#ef4444' },
    { name: 'Supporting', value: characters.filter(c => c.role === 'supporting').length, color: '#10b981' },
    { name: 'Minor', value: characters.filter(c => c.role === 'minor').length, color: '#f59e0b' },
  ];

  const chapterStatusData = [
    { name: 'Draft', value: chapters.filter(c => c.status === 'draft').length, color: '#6b7280' },
    { name: 'In Progress', value: chapters.filter(c => c.status === 'in-progress').length, color: '#3b82f6' },
    { name: 'Completed', value: chapters.filter(c => c.status === 'completed').length, color: '#10b981' },
    { name: 'Archived', value: chapters.filter(c => c.status === 'archived').length, color: '#f59e0b' },
  ];

  const recentEvents = filteredEvents.slice(-5).reverse();
  const recentChapters = filteredChapters.slice(-5).reverse();

  const stats = [
    {
      name: 'Characters',
      value: filteredCharacters.length,
      icon: Users,
      color: 'text-blue-600',
      bgColor: 'bg-blue-100',
      href: '/characters'
    },
    {
      name: 'Events',
      value: filteredEvents.length,
      icon: Calendar,
      color: 'text-green-600',
      bgColor: 'bg-green-100',
      href: '/events'
    },
    {
      name: 'Chapters',
      value: filteredChapters.length,
      icon: FileText,
      color: 'text-purple-600',
      bgColor: 'bg-purple-100',
      href: '/chapters'
    },
    {
      name: 'Plots',
      value: filteredPlots.length,
      icon: GitBranch,
      color: 'text-orange-600',
      bgColor: 'bg-orange-100',
      href: '/plots'
    },
  ];

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1">Overview of your story management</p>
        </div>
        <div className="flex space-x-3">
          <Link
            to="/characters"
            className="btn btn-primary btn-md"
          >
            <Plus className="h-4 w-4 mr-2" />
            Add Character
          </Link>
          <Link
            to="/events"
            className="btn btn-secondary btn-md"
          >
            <Plus className="h-4 w-4 mr-2" />
            Add Event
          </Link>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <Link
              key={stat.name}
              to={stat.href}
              className="card p-6 hover:shadow-md transition-shadow"
            >
              <div className="flex items-center">
                <div className={`p-3 rounded-lg ${stat.bgColor}`}>
                  <Icon className={`h-6 w-6 ${stat.color}`} />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">{stat.name}</p>
                  <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
                </div>
              </div>
            </Link>
          );
        })}
      </div>

      {/* Word Count Overview */}
      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900">Word Count</h2>
          <div className="text-3xl font-bold text-primary-600">
            {wordCountStats.total.toLocaleString()}
          </div>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-3">Daily Progress</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={wordCountData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip />
                  <Line 
                    type="monotone" 
                    dataKey="words" 
                    stroke="#3b82f6" 
                    strokeWidth={2}
                    dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-3">Character Roles</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={characterRoleData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={100}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {characterRoleData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Events */}
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900">Recent Events</h2>
            <Link to="/events" className="text-primary-600 hover:text-primary-700 text-sm font-medium">
              View all
            </Link>
          </div>
          <div className="space-y-3">
            {recentEvents.length > 0 ? (
              recentEvents.map((event) => (
                <div key={event.id} className="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg">
                  <Calendar className="h-5 w-5 text-gray-400 mt-0.5" />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900 truncate">{event.title}</p>
                    <p className="text-xs text-gray-500">{event.date.toLocaleDateString()}</p>
                    <p className="text-xs text-gray-600 mt-1 line-clamp-2">{event.description}</p>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-8 text-gray-500">
                <Calendar className="h-12 w-12 mx-auto mb-3 text-gray-300" />
                <p>No events yet</p>
                <Link to="/events" className="text-primary-600 hover:text-primary-700 text-sm">
                  Create your first event
                </Link>
              </div>
            )}
          </div>
        </div>

        {/* Recent Chapters */}
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900">Recent Chapters</h2>
            <Link to="/chapters" className="text-primary-600 hover:text-primary-700 text-sm font-medium">
              View all
            </Link>
          </div>
          <div className="space-y-3">
            {recentChapters.length > 0 ? (
              recentChapters.map((chapter) => (
                <div key={chapter.id} className="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg">
                  <FileText className="h-5 w-5 text-gray-400 mt-0.5" />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900 truncate">{chapter.title}</p>
                    <div className="flex items-center space-x-2 mt-1">
                      <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                        chapter.status === 'completed' ? 'bg-green-100 text-green-800' :
                        chapter.status === 'in-progress' ? 'bg-blue-100 text-blue-800' :
                        chapter.status === 'draft' ? 'bg-gray-100 text-gray-800' :
                        'bg-yellow-100 text-yellow-800'
                      }`}>
                        {chapter.status.replace('-', ' ')}
                      </span>
                      <span className="text-xs text-gray-500">{chapter.wordCount} words</span>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-8 text-gray-500">
                <FileText className="h-12 w-12 mx-auto mb-3 text-gray-300" />
                <p>No chapters yet</p>
                <Link to="/chapters" className="text-primary-600 hover:text-primary-700 text-sm">
                  Create your first chapter
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Chapter Status Overview */}
      <div className="card p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Chapter Status Distribution</h2>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={chapterStatusData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={100}
                paddingAngle={5}
                dataKey="value"
              >
                {chapterStatusData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;