import { useParams } from 'next/navigation'
import { useQuery } from 'react-query'
import axios from 'axios'
import { Stream } from '@/types/stream'
import { Clip } from '@/types/clip'
import { Summary } from '@/types/summary'
import ClipList from '@/components/ClipList'
import SummaryView from '@/components/SummaryView'
import TranscriptView from '@/components/TranscriptView'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

export default function StreamDetail() {
  const params = useParams()
  const id = params.id as string

  const { data: stream, isLoading: streamLoading } = useQuery<Stream>(
    `stream-${id}`,
    async () => {
      const { data } = await axios.get(`${API_URL}/streams/${id}`)
      return data
    }
  )

  const { data: clips, isLoading: clipsLoading } = useQuery<Clip[]>(
    `clips-${id}`,
    async () => {
      const { data } = await axios.get(`${API_URL}/streams/${id}/clips`)
      return data
    }
  )

  const { data: summary, isLoading: summaryLoading } = useQuery<Summary>(
    `summary-${id}`,
    async () => {
      const { data } = await axios.get(`${API_URL}/streams/${id}/summary`)
      return data
    }
  )

  if (streamLoading || clipsLoading || summaryLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4">Loading stream data...</p>
        </div>
      </div>
    )
  }

  if (!stream) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold mb-4">Stream not found</h1>
          <p>The requested stream could not be found.</p>
        </div>
      </div>
    )
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">{stream.title}</h1>
        <p className="text-gray-600 mb-4">{stream.channel_name}</p>
        <div className="flex flex-wrap gap-4">
          <span className="bg-blue-100 text-blue-800 text-xs px-2.5 py-0.5 rounded">
            Status: {stream.status}
          </span>
          <span className="bg-green-100 text-green-800 text-xs px-2.5 py-0.5 rounded">
            Platform: {stream.platform}
          </span>
          <span className="bg-purple-100 text-purple-800 text-xs px-2.5 py-0.5 rounded">
            Duration: {formatDuration(stream.duration)}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        <div className="bg-white p-4 rounded-lg shadow">
          <h2 className="text-xl font-bold mb-4">Summary</h2>
          {summary ? (
            <SummaryView summary={summary} />
          ) : (
            <p>No summary available yet.</p>
          )}
        </div>
        
        <div className="bg-white p-4 rounded-lg shadow">
          <h2 className="text-xl font-bold mb-4">Clips</h2>
          {clips && clips.length > 0 ? (
            <ClipList clips={clips} />
          ) : (
            <p>No clips available yet.</p>
          )}
        </div>
      </div>

      <div className="bg-white p-4 rounded-lg shadow mb-8">
        <h2 className="text-xl font-bold mb-4">Transcript</h2>
        <TranscriptView streamId={id} />
      </div>
      
      <div className="flex justify-center">
        <button className="px-6 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600" onClick={() => exportSummary(id)}>
          Export Summary
        </button>
      </div>
    </div>
  )
}

function formatDuration(seconds?: number): string {
  if (!seconds) return "Unknown";
  
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const secs = seconds % 60;
  
  let result = "";
  if (hours > 0) {
    result += `${hours}h `;
  }
  if (minutes > 0) {
    result += `${minutes}m `;
  }
  result += `${secs}s`;
  
  return result;
}

async function exportSummary(streamId: string) {
  try {
    const { data } = await axios.post(`${API_URL}/export/summary/${streamId}`);
    alert(`Summary exported successfully to ${data.download_url}`);
  } catch (error) {
    console.error('Error exporting summary:', error);
    alert('Failed to export summary');
  }
}