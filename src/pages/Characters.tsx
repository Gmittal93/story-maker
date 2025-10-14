import React, { useState } from 'react';
import { Plus, Search, Filter, Edit, Trash2, Eye, EyeOff } from 'lucide-react';
import { useStore } from '../store/useStore';
import { Character } from '../types';
import CharacterModal from '../components/CharacterModal';
import CharacterCard from '../components/CharacterCard';

const Characters: React.FC = () => {
  const { 
    getFilteredCharacters, 
    deleteCharacter, 
    searchQuery, 
    setSearchQuery,
    selectedTags,
    setSelectedTags,
    tags
  } = useStore();
  
  const [showModal, setShowModal] = useState(false);
  const [editingCharacter, setEditingCharacter] = useState<Character | null>(null);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [roleFilter, setRoleFilter] = useState<string>('all');

  const characters = getFilteredCharacters();
  const filteredCharacters = roleFilter === 'all' 
    ? characters 
    : characters.filter(char => char.role === roleFilter);

  const handleEdit = (character: Character) => {
    setEditingCharacter(character);
    setShowModal(true);
  };

  const handleDelete = (id: string) => {
    if (window.confirm('Are you sure you want to delete this character?')) {
      deleteCharacter(id);
    }
  };

  const handleCloseModal = () => {
    setShowModal(false);
    setEditingCharacter(null);
  };

  const roleOptions = [
    { value: 'all', label: 'All Roles' },
    { value: 'protagonist', label: 'Protagonists' },
    { value: 'antagonist', label: 'Antagonists' },
    { value: 'supporting', label: 'Supporting' },
    { value: 'minor', label: 'Minor' },
  ];

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Characters</h1>
          <p className="text-gray-600 mt-1">Manage your story's characters</p>
        </div>
        <div className="flex items-center space-x-3">
          <button
            onClick={() => setViewMode(viewMode === 'grid' ? 'list' : 'grid')}
            className="btn btn-outline btn-md"
          >
            {viewMode === 'grid' ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
          </button>
          <button
            onClick={() => setShowModal(true)}
            className="btn btn-primary btn-md"
          >
            <Plus className="h-4 w-4 mr-2" />
            Add Character
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between space-y-4 lg:space-y-0">
          <div className="flex flex-col sm:flex-row space-y-2 sm:space-y-0 sm:space-x-4">
            {/* Search */}
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search characters..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="input pl-10"
              />
            </div>

            {/* Role Filter */}
            <select
              value={roleFilter}
              onChange={(e) => setRoleFilter(e.target.value)}
              className="select min-w-[150px]"
            >
              {roleOptions.map(option => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>

          {/* Tag Filter */}
          <div className="flex flex-wrap gap-2">
            {tags.map(tag => (
              <button
                key={tag.id}
                onClick={() => {
                  if (selectedTags.includes(tag.id)) {
                    setSelectedTags(selectedTags.filter(id => id !== tag.id));
                  } else {
                    setSelectedTags([...selectedTags, tag.id]);
                  }
                }}
                className={`px-3 py-1 rounded-full text-xs font-medium transition-colors ${
                  selectedTags.includes(tag.id)
                    ? 'bg-primary-100 text-primary-700 border border-primary-300'
                    : 'bg-gray-100 text-gray-700 border border-gray-300 hover:bg-gray-200'
                }`}
                style={{ 
                  borderColor: selectedTags.includes(tag.id) ? tag.color : undefined,
                  backgroundColor: selectedTags.includes(tag.id) ? `${tag.color}20` : undefined
                }}
              >
                {tag.name}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-blue-600">
            {characters.filter(c => c.role === 'protagonist').length}
          </div>
          <div className="text-sm text-gray-600">Protagonists</div>
        </div>
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-red-600">
            {characters.filter(c => c.role === 'antagonist').length}
          </div>
          <div className="text-sm text-gray-600">Antagonists</div>
        </div>
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-green-600">
            {characters.filter(c => c.role === 'supporting').length}
          </div>
          <div className="text-sm text-gray-600">Supporting</div>
        </div>
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-yellow-600">
            {characters.filter(c => c.role === 'minor').length}
          </div>
          <div className="text-sm text-gray-600">Minor</div>
        </div>
      </div>

      {/* Characters List */}
      {filteredCharacters.length > 0 ? (
        <div className={`
          ${viewMode === 'grid' 
            ? 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6' 
            : 'space-y-4'
          }
        `}>
          {filteredCharacters.map((character) => (
            <CharacterCard
              key={character.id}
              character={character}
              viewMode={viewMode}
              onEdit={handleEdit}
              onDelete={handleDelete}
            />
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <div className="mx-auto h-24 w-24 text-gray-300 mb-4">
            <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197m13.5-9a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0z" />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">No characters found</h3>
          <p className="text-gray-600 mb-4">
            {searchQuery || selectedTags.length > 0 || roleFilter !== 'all'
              ? 'Try adjusting your search or filters'
              : 'Get started by creating your first character'
            }
          </p>
          <button
            onClick={() => setShowModal(true)}
            className="btn btn-primary btn-md"
          >
            <Plus className="h-4 w-4 mr-2" />
            Add Character
          </button>
        </div>
      )}

      {/* Character Modal */}
      {showModal && (
        <CharacterModal
          character={editingCharacter}
          onClose={handleCloseModal}
        />
      )}
    </div>
  );
};

export default Characters;