import type { Analytics, Goal, Plan, ChatResponse, PantryItem, ShoppingList } from '../types';

const API_BASE = '/api';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({ error: response.statusText }));
    throw new Error(err.detail || err.error || 'Request failed');
  }
  return response.json() as Promise<T>;
}

export const api = {
  // User
  createUser: (name: string, email?: string) =>
    request<{ id: string; name: string; email?: string; created_at: string }>(
      '/user/create', { method: 'POST', body: JSON.stringify({ name, email }) }
    ),

  // Profile
  updateProfile: (data: Record<string, unknown>) =>
    request<Record<string, unknown>>('/profile/update', { method: 'POST', body: JSON.stringify(data) }),

  // Goals
  createGoal: (data: Record<string, unknown>) =>
    request<Goal>('/goal/create', { method: 'POST', body: JSON.stringify(data) }),
  getGoals: (userId: string) => request<Goal[]>(`/goals/${userId}`),
  updateGoal: (goalId: string, data: Record<string, unknown>) =>
    request<Goal>(`/goal/${goalId}`, { method: 'PUT', body: JSON.stringify(data) }),

  // Plans
  generatePlan: (data: Record<string, unknown>) =>
    request<Plan>('/plan/generate', { method: 'POST', body: JSON.stringify(data) }),
  getPlans: (userId: string) => request<Plan[]>(`/plans/${userId}`),

  // Pantry
  getPantry: (userId: string) => request<PantryItem[]>(`/pantry/${userId}`),
  addPantryItem: (userId: string, data: Record<string, unknown>) =>
    request<PantryItem>(`/pantry/${userId}`, { method: 'POST', body: JSON.stringify(data) }),

  // Shopping List
  getShoppingList: (userId: string) => request<ShoppingList>(`/shopping-list/${userId}`),

  // Chat
  chat: (userId: string, message: string, sessionId?: string, imageUrl?: string) =>
    request<ChatResponse>(
      '/chat', { method: 'POST', body: JSON.stringify({ user_id: userId, message, session_id: sessionId, image_url: imageUrl }) }
    ),

  chatStream: async function* (userId: string, message: string, sessionId?: string, imageUrl?: string) {
    const response = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId, message, session_id: sessionId, image_url: imageUrl })
    });
    
    if (!response.ok) throw new Error('Request failed');
    if (!response.body) throw new Error('No readable stream available');
    
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    
    let buffer = '';
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            yield JSON.parse(line.slice(6));
          } catch (e) {
            console.error('Failed to parse SSE line', e);
          }
        }
      }
    }
  },

  // Analytics
  getAnalytics: (userId: string) => request<Analytics>(`/analytics/${userId}`),

  // History
  getHistory: (userId: string) =>
    request<{ messages: { id: string; role: string; content: string; intent?: string; created_at: string; session_id?: string }[]; total: number }>(`/history/${userId}?t=${Date.now()}`),
  deleteMessage: (msgId: string) =>
    request<{ status: string }>(`/messages/${msgId}`, { method: 'DELETE' }),

  // Recommendations
  getRecommendations: (userId: string) => request<Record<string, unknown>[]>(`/recommendations/${userId}`),

  // Health
  health: () => request<{ status: string }>('/health'),
};
