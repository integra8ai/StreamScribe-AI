import React from 'react';
import { Summary } from '@/types/summary';
import { formatTime } from '@/utils/formatters';

interface SummaryViewProps {
  summary: Summary;
}

const SummaryView: React.FC<SummaryViewProps> = ({ summary }) => {
  return (
    <div>
      <div className="prose max-w-none mb-6">
        <p>{summary.summary_text}</p>
      </div>
      
      {summary.timeline && summary.timeline.length > 0 && (
        <div>
          <h3 className="text-lg font-bold mb-3">Highlights Timeline</h3>
          <div className="space-y-2">
            {summary.timeline.map((event, index) => (
              <div key={index} className="flex items-start">
                <div className="flex-shrink-0 w-16 text-sm font-medium text-gray-500">
                  {formatTime(event.timestamp)}
                </div>
                <div className="flex-grow">
                  <span className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded mr-2">
                    {event.type}
                  </span>
                  <span>{event.description}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default SummaryView;