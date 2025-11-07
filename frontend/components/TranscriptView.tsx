import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { formatTime } from '@/utils/formatters';

interface TranscriptSegment {
  id: number;
  timestamp: number;
  text: string;
  speaker?: string;
  confidence?: number;
}

interface TranscriptViewProps {
  streamId: string;
}

const TranscriptView: React.FC<TranscriptViewProps> = ({ streamId }) => {
  const [segments, setSegments] = useState<TranscriptSegment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filteredSegments, setFilteredSegments] = useState<TranscriptSegment[]>([]);

  useEffect(() => {
    const fetchTranscript = async () => {
      try {
        setLoading(true);
        const response = await axios.get(`/api/transcript/${streamId}`);
        setSegments(response.data);
        setFilteredSegments(response.data);
        setLoading(false);
      } catch (err) {
        console.error('Error fetching transcript:', err);
        setError('Failed to load transcript');
        setLoading(false);
      }
    };

    fetchTranscript();
  }, [streamId]);

  useEffect(() => {
    if (searchTerm) {
      const filtered = segments.filter(segment =>
        segment.text.toLowerCase().includes(searchTerm.toLowerCase())
      );
      setFilteredSegments(filtered);
    } else {
      setFilteredSegments(segments);
    }
  }, [searchTerm, segments]);

  const handleJumpToTime = (timestamp: number) => {
    // This would integrate with a video player to jump to a specific time
    console.log(`Jump to timestamp: ${timestamp}`);
  };

  if (loading) {
    return <div className="text-center py-4">Loading transcript...</div>;
  }

  if (error) {
    return <div className="text-center py-4 text-red-500">{error}</div>;
  }

  if (segments.length === 0) {
    return <div className="text-center py-4">No transcript available</div>;
  }

  return (
    <div>
      <div className="mb-4">
        <input
          type="text"
          placeholder="Search transcript..."
          className="w-full p-2 border rounded"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      <div className="max-h-96 overflow-y-auto">
        {filteredSegments.map((segment) => (
          <div
            key={segment.id}
            className="p-3 border-b hover:bg-gray-50 cursor-pointer"
            onClick={() => handleJumpToTime(segment.timestamp)}
          >
            <div className="flex items-center mb-1">
              <span className="text-sm font-medium text-gray-500 mr-2">
                {formatTime(segment.timestamp)}
              </span>
              {segment.confidence && (
                <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">
                  {Math.round(segment.confidence * 100)}%
                </span>
              )}
              {segment.speaker && (
                <span className="ml-auto text-sm text-blue-600">
                  {segment.speaker}
                </span>
              )}
            </div>
            <p className="text-gray-800">{segment.text}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

export default TranscriptView;