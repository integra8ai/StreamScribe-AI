import React from 'react';
import { Clip } from '@/types/clip';
import { formatTime } from '@/utils/formatters';

interface ClipCardProps {
  clip: Clip;
}

const ClipCard: React.FC<ClipCardProps> = ({ clip }) => {
  return (
    <div className="border rounded-lg overflow-hidden shadow-md">
      {clip.thumbnail_url ? (
        <img
          src={clip.thumbnail_url}
          alt={`Clip at ${formatTime(clip.start_time)}`}
          className="w-full h-40 object-cover"
        />
      ) : (
        <div className="w-full h-40 bg-gray-200 flex items-center justify-center">
          <span className="text-gray-500">No thumbnail</span>
        </div>
      )}
      
      <div className="p-4">
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-medium text-gray-500">
            {formatTime(clip.start_time)} - {formatTime(clip.end_time)}
          </span>
          <span className="text-sm font-bold text-blue-600">
            Score: {clip.score.toFixed(2)}
          </span>
        </div>
        
        {clip.tags.length > 0 && (
          <div className="flex flex-wrap gap-1 mb-2">
            {clip.tags.map((tag, index) => (
              <span
                key={index}
                className="bg-gray-100 text-gray-800 text-xs px-2 py-1 rounded"
              >
                {tag}
              </span>
            ))}
          </div>
        )}
        
        <div className="flex justify-between items-center mt-4">
          <a
            href={clip.clip_url || '#'}
            target="_blank"
            rel="noopener noreferrer"
            className="text-blue-500 hover:underline text-sm"
          >
            View Clip
          </a>
          
          {clip.is_approved !== undefined && (
            <span
              className={`text-xs px-2 py-1 rounded ${
                clip.is_approved
                  ? 'bg-green-100 text-green-800'
                  : 'bg-yellow-100 text-yellow-800'
              }`}
            >
              {clip.is_approved ? 'Approved' : 'Pending'}
            </span>
          )}
        </div>
      </div>
    </div>
  );
};

export default ClipCard;