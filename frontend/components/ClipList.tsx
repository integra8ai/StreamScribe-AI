import React, { useState } from 'react';
import { Clip } from '@/types/clip';
import ClipCard from './ClipCard';

interface ClipListProps {
  clips: Clip[];
}

const ClipList: React.FC<ClipListProps> = ({ clips }) => {
  const [sortBy, setSortBy] = useState<'score' | 'start_time'>('score');
  const [filterTag, setFilterTag] = useState<string>('');

  // Extract all unique tags from clips
  const allTags = Array.from(
    new Set(clips.flatMap(clip => clip.tags))
  );

  // Filter and sort clips
  const filteredClips = clips
    .filter(clip => 
      filterTag === '' || clip.tags.includes(filterTag)
    )
    .sort((a, b) => {
      if (sortBy === 'score') {
        return b.score - a.score;
      } else {
        return a.start_time - b.start_time;
      }
    });

  return (
    <div>
      <div className="flex flex-wrap gap-2 mb-4">
        <div className="flex items-center">
          <label className="mr-2 text-sm font-medium">Sort by:</label>
          <select
            className="p-2 border rounded text-sm"
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as 'score' | 'start_time')}
          >
            <option value="score">Score</option>
            <option value="start_time">Start Time</option>
          </select>
        </div>

        <div className="flex items-center">
          <label className="mr-2 text-sm font-medium">Filter by tag:</label>
          <select
            className="p-2 border rounded text-sm"
            value={filterTag}
            onChange={(e) => setFilterTag(e.target.value)}
          >
            <option value="">All</option>
            {allTags.map(tag => (
              <option key={tag} value={tag}>{tag}</option>
            ))}
          </select>
        </div>
      </div>

      {filteredClips.length === 0 ? (
        <p>No clips found with the current filters.</p>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {filteredClips.map(clip => (
            <ClipCard key={clip.id} clip={clip} />
          ))}
        </div>
      )}
    </div>
  );
};

export default ClipList;