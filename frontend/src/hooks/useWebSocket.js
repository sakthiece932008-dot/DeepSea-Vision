import { useEffect, useRef, useState } from 'react';

export function useWebSocket() {
  const [ws, setWs] = useState(null);
  const wsRef = useRef(null);
  const reconnectAttempts = useRef(0);
  const maxReconnectAttempts = 5;
  const reconnectDelay = useRef(1000);

  useEffect(() => {
    const connectWebSocket = () => {
      try {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/api/ws`;
        
        const socket = new WebSocket(wsUrl);

        socket.onopen = () => {
          console.log('WebSocket connected');
          setWs(socket);
          wsRef.current = socket;
          reconnectAttempts.current = 0;
          reconnectDelay.current = 1000;
        };

        socket.onerror = (error) => {
          console.error('WebSocket error:', error);
        };

        socket.onclose = () => {
          console.log('WebSocket closed');
          setWs(null);
          
          // Attempt reconnect
          if (reconnectAttempts.current < maxReconnectAttempts) {
            reconnectAttempts.current += 1;
            console.log(
              `Reconnecting... (attempt ${reconnectAttempts.current}/${maxReconnectAttempts})`
            );
            
            setTimeout(() => {
              connectWebSocket();
            }, reconnectDelay.current);
            
            // Exponential backoff
            reconnectDelay.current = Math.min(reconnectDelay.current * 2, 10000);
          }
        };
      } catch (error) {
        console.error('Failed to connect WebSocket:', error);
      }
    };

    connectWebSocket();

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  return ws;
}
