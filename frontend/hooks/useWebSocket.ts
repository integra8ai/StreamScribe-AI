import { useEffect, useState } from 'react';
import io from 'socket.io-client';

interface UseWebSocketOptions {
  url?: string;
  streamId?: string;
}

interface ProcessingUpdate {
  streamId: number;
  status: string;
  progress: number;
  clipsGenerated?: number;
  summaryCompleted?: boolean;
}

export function useWebSocket(options: UseWebSocketOptions) {
  const { url = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000', streamId } = options;
  const [connectionStatus, setConnectionStatus] = useState<'connecting' | 'connected' | 'disconnected'>('disconnected');
  const [updates, setUpdates] = useState<ProcessingUpdate[]>([]);
  const [socket, setSocket] = useState<any>(null);

  useEffect(() => {
    // Create socket connection
    const socketConnection = io(url, {
      path: '/api/socket.io',
      transports: ['websocket'],
      reconnection: true,
      reconnectionAttempts: 5,
      reconnectionDelay: 1000,
    });

    setSocket(socketConnection);
    setConnectionStatus('connecting');

    // Connection event handlers
    socketConnection.on('connect', () => {
      setConnectionStatus('connected');
      if (streamId) {
        socketConnection.emit('subscribe', { streamId });
      }
    });

    socketConnection.on('disconnect', () => {
      setConnectionStatus('disconnected');
    });

    socketConnection.on('connect_error', () => {
      setConnectionStatus('disconnected');
    });

    // Processing update handler
    socketConnection.on('processing_update', (data: ProcessingUpdate) => {
      setUpdates((prev) => [...prev, data]);
    });

    return () => {
      socketConnection.disconnect();
    };
  }, [url, streamId]);

  // Function to subscribe to stream updates
  const subscribeToStream = (id: number) => {
    if (socket && connectionStatus === 'connected') {
      socket.emit('subscribe', { streamId: id });
    }
  };

  return {
    connectionStatus,
    updates,
    subscribeToStream,
  };
}