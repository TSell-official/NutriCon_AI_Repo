import { useState, useCallback, useEffect } from 'react';
import { api } from '../services/api';
import type { ChatMessage, ChatResponse } from '../types';

export function useChat(userId: string) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if ('Notification' in window && Notification.permission === 'default') {
      Notification.requestPermission().catch(console.error);
    }
  }, []);

  const sendMessage = useCallback(async (content: string, imageUrl?: string) => {
    if ((!content.trim() && !imageUrl) || isLoading) return;

    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content,
      created_at: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMsg]);
    setIsLoading(true);
    setError(null);

    try {
      const aiMsgId = (Date.now() + 1).toString();
      const aiMsg: ChatMessage = {
        id: aiMsgId,
        role: 'assistant',
        content: '',
        reasoning: '',
        created_at: new Date().toISOString(),
      };
      setMessages(prev => [...prev, aiMsg]);

      let finalMessage = '';
      
      for await (const event of api.chatStream(userId, content, sessionId, imageUrl)) {
        if (event.type === 'chunk') {
          setMessages(prev => prev.map(m => m.id === aiMsgId ? { ...m, content: m.content + event.content } : m));
        } else if (event.type === 'result') {
          setSessionId(event.session_id);
          finalMessage = event.message;
          setMessages(prev => {
            const updated = [...prev];
            // Update pessimistic user message with new session_id if missing
            let lastUserIdx = -1;
            for (let i = updated.length - 1; i >= 0; i--) {
              if (updated[i].role === 'user') {
                lastUserIdx = i;
                break;
              }
            }
            if (lastUserIdx !== -1 && !updated[lastUserIdx].session_id) {
              updated[lastUserIdx] = { ...updated[lastUserIdx], session_id: event.session_id };
            }

            return updated.map(m => m.id === aiMsgId ? { 
              ...m, 
              content: event.message, 
              session_id: event.session_id, 
              intent: event.intent
            } : m);
          });
        }
      }

      // Send browser notification if tab is not in focus
      if (document.hidden && 'Notification' in window && Notification.permission === 'granted' && finalMessage) {
        const bodyText = finalMessage.length > 60 ? finalMessage.substring(0, 60) + '...' : finalMessage;
        new Notification('NutriCon AI', { body: bodyText });
      }

    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to send message';
      setError(message);
      const errMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `I'm having trouble connecting right now. Please try again. (${message})`,
        created_at: new Date().toISOString(),
      };
      setMessages(prev => [...prev, errMsg]);
    } finally {
      setIsLoading(false);
    }
  }, [userId, sessionId, isLoading]);

  const clearMessages = useCallback(() => {
    setMessages([]);
    setSessionId(undefined);
  }, []);

  const fetchHistory = useCallback(async () => {
    try {
      const { messages: history } = await api.getHistory(userId);
      return history as ChatMessage[];
    } catch (err) {
      console.error('Failed to load history', err);
      return [];
    }
  }, [userId]);

  const loadSession = useCallback((sessionMessages: ChatMessage[], sid: string) => {
    setMessages(sessionMessages);
    setSessionId(sid);
  }, []);

  const handleDeleteMessage = useCallback(async (msgId: string) => {
    setMessages(prev => prev.filter(m => m.id !== msgId));
    try {
      await api.deleteMessage(msgId);
    } catch (err) {
      console.error('Failed to delete message', err);
    }
  }, []);

  return { messages, isLoading, error, sessionId, sendMessage, clearMessages, fetchHistory, loadSession, handleDeleteMessage };
}
