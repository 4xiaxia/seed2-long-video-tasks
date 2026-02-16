import { useEffect, useRef } from 'react';
import { wsClient } from '@/lib/websocket';
import { WebSocketEventType } from '@/types';
import { useAuthStore } from '@/stores/authStore';

type EventHandler<T = any> = (payload: T) => void;

export function useWebSocket() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const token = typeof window !== 'undefined' ? localStorage.getItem('accessToken') : null;

  useEffect(() => {
    if (isAuthenticated && token) {
      wsClient.connect(token);
    }

    return () => {
      wsClient.disconnect();
    };
  }, [isAuthenticated, token]);

  return {
    isConnected: wsClient.isConnected(),
    send: wsClient.send.bind(wsClient),
  };
}

export function useWebSocketEvent<T = any>(
  eventType: WebSocketEventType,
  handler: EventHandler<T>
) {
  const handlerRef = useRef(handler);

  useEffect(() => {
    handlerRef.current = handler;
  }, [handler]);

  useEffect(() => {
    const wrappedHandler = (payload: T) => {
      handlerRef.current(payload);
    };

    const unsubscribe = wsClient.on(eventType, wrappedHandler);

    return () => {
      unsubscribe();
    };
  }, [eventType]);
}
