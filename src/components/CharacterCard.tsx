import React from 'react';
import { Edit, Trash2, User } from 'lucide-react';
import { Character } from '../types';

interface CharacterCardProps {
  character: Character;
  viewMode: 'grid' | 'list';
  onEdit: (character: Character) => void;
  onDelete: (id: string) => void;
}

const CharacterCard: React.FC<CharacterCardProps> = ({
  character,
  viewMode,
  onEdit,
  onDelete
}) => {
  const getRoleColor = (role: string) => {
    switch (role) {
      case 'protagonist':
        return 'bg-blue-100 text-blue-800';
      case 'antagonist':
        return 'bg-red-100 text-red-800';
      case 'supporting':
        return 'bg-green-100 text-green-800';
      case 'minor':
        return 'bg-yellow-100 text-yellow-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  if (viewMode === 'list') {
    return (
      <div className="card p-4 hover:shadow-md transition-shadow">
        <div className="flex items-center space-x-4">
          <div className="flex-shrink-0">
            <div className="h-12 w-12 bg-primary-100 rounded-full flex items-center justify-center">
              <User className="h-6 w-6 text-primary-600" />
            </div>
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-medium text-gray-900 truncate">
                {character.name}
              </h3>
              <div className="flex items-center space-x-2">
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getRoleColor(character.role)}`}>
                  {character.role}
                </span>
                <button
                  onClick={() => onEdit(character)}
                  className="p-1 text-gray-400 hover:text-gray-600"
                >
                  <Edit className="h-4 w-4" />
                </button>
                <button
                  onClick={() => onDelete(character.id)}
                  className="p-1 text-gray-400 hover:text-red-600"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
            <p className="text-sm text-gray-600 mt-1 line-clamp-2">
              {character.description}
            </p>
            {character.age && (
              <p className="text-xs text-gray-500 mt-1">
                Age: {character.age}
              </p>
            )}
            {character.tags.length > 0 && (
              <div className="flex flex-wrap gap-1 mt-2">
                {character.tags.slice(0, 3).map((tagId, index) => (
                  <span
                    key={index}
                    className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-gray-100 text-gray-800"
                  >
                    Tag {index + 1}
                  </span>
                ))}
                {character.tags.length > 3 && (
                  <span className="text-xs text-gray-500">
                    +{character.tags.length - 3} more
                  </span>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="card p-6 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          <div className="h-12 w-12 bg-primary-100 rounded-full flex items-center justify-center">
            <User className="h-6 w-6 text-primary-600" />
          </div>
          <div>
            <h3 className="text-lg font-medium text-gray-900">{character.name}</h3>
            {character.age && (
              <p className="text-sm text-gray-500">Age: {character.age}</p>
            )}
          </div>
        </div>
        <div className="flex items-center space-x-1">
          <button
            onClick={() => onEdit(character)}
            className="p-1 text-gray-400 hover:text-gray-600"
          >
            <Edit className="h-4 w-4" />
          </button>
          <button
            onClick={() => onDelete(character.id)}
            className="p-1 text-gray-400 hover:text-red-600"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>
      </div>

      <div className="space-y-3">
        <div>
          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getRoleColor(character.role)}`}>
            {character.role}
          </span>
        </div>

        <div>
          <h4 className="text-sm font-medium text-gray-900 mb-1">Description</h4>
          <p className="text-sm text-gray-600 line-clamp-3">
            {character.description}
          </p>
        </div>

        {character.appearance && (
          <div>
            <h4 className="text-sm font-medium text-gray-900 mb-1">Appearance</h4>
            <p className="text-sm text-gray-600 line-clamp-2">
              {character.appearance}
            </p>
          </div>
        )}

        {character.personality && (
          <div>
            <h4 className="text-sm font-medium text-gray-900 mb-1">Personality</h4>
            <p className="text-sm text-gray-600 line-clamp-2">
              {character.personality}
            </p>
          </div>
        )}

        {character.tags.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-gray-900 mb-2">Tags</h4>
            <div className="flex flex-wrap gap-1">
              {character.tags.slice(0, 4).map((tagId, index) => (
                <span
                  key={index}
                  className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-gray-100 text-gray-800"
                >
                  Tag {index + 1}
                </span>
              ))}
              {character.tags.length > 4 && (
                <span className="text-xs text-gray-500">
                  +{character.tags.length - 4} more
                </span>
              )}
            </div>
          </div>
        )}

        {character.relationships.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-gray-900 mb-2">Relationships</h4>
            <div className="space-y-1">
              {character.relationships.slice(0, 2).map((rel, index) => (
                <div key={index} className="text-xs text-gray-600">
                  <span className="font-medium">{rel.relationship}:</span> {rel.description}
                </div>
              ))}
              {character.relationships.length > 2 && (
                <div className="text-xs text-gray-500">
                  +{character.relationships.length - 2} more relationships
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default CharacterCard;