/**
 * API service for interacting with the Nudgebox backend
 */

import type {
  Document,
  DocumentWithExtractedData,
  InboxEntry,
  Task,
  Reminder,
  Tag,
  DashboardData,
  CalendarData,
  AppSetting,
  StorageInfo,
  TaskFormData,
  InboxFormData,
  ReminderFormData,
  DocumentFormData,
} from '../types';

const API_BASE_URL = 'http://localhost:8000';

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = 'ApiError';
  }
}

async function fetchAPI<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new ApiError(response.status, error.detail || 'Request failed');
  }

  return response.json();
}

// Dashboard API
export const dashboardAPI = {
  getDashboard: () => fetchAPI<DashboardData>('/api/dashboard/'),
};

// Documents API
export const documentsAPI = {
  list: (params?: { search?: string; category?: string }) => {
    const query = new URLSearchParams(params as Record<string, string>).toString();
    return fetchAPI<Document[]>(`/api/documents/${query ? `?${query}` : ''}`);
  },

  get: (id: number) => fetchAPI<Document>(`/api/documents/${id}`),

  upload: async (file: File): Promise<DocumentWithExtractedData> => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE_URL}/api/documents/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Upload failed' }));
      throw new ApiError(response.status, error.detail);
    }

    return response.json();
  },

  update: (id: number, data: DocumentFormData) =>
    fetchAPI<Document>(`/api/documents/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  delete: (id: number) =>
    fetchAPI(`/api/documents/${id}`, { method: 'DELETE' }),

  download: (id: number) => `${API_BASE_URL}/api/documents/download/${id}`,
};

// Inbox API
export const inboxAPI = {
  list: (params?: { search?: string; include_archived?: boolean }) => {
    const query = new URLSearchParams(params as Record<string, string>).toString();
    return fetchAPI<InboxEntry[]>(`/api/inbox/${query ? `?${query}` : ''}`);
  },

  get: (id: number) => fetchAPI<InboxEntry>(`/api/inbox/${id}`),

  create: (data: InboxFormData) =>
    fetchAPI<InboxEntry>('/api/inbox/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  update: (id: number, data: Partial<InboxFormData>) =>
    fetchAPI<InboxEntry>(`/api/inbox/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  delete: (id: number) =>
    fetchAPI(`/api/inbox/${id}`, { method: 'DELETE' }),

  archive: (id: number) =>
    fetchAPI(`/api/inbox/${id}/archive`, { method: 'POST' }),

  unarchive: (id: number) =>
    fetchAPI(`/api/inbox/${id}/unarchive`, { method: 'POST' }),
};

// Tasks API
export const tasksAPI = {
  list: (params?: { status?: string; priority?: string; search?: string }) => {
    const query = new URLSearchParams(params as Record<string, string>).toString();
    return fetchAPI<Task[]>(`/api/tasks/${query ? `?${query}` : ''}`);
  },

  get: (id: number) => fetchAPI<Task>(`/api/tasks/${id}`),

  create: (data: TaskFormData) =>
    fetchAPI<Task>('/api/tasks/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  update: (id: number, data: Partial<TaskFormData>) =>
    fetchAPI<Task>(`/api/tasks/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  delete: (id: number) =>
    fetchAPI(`/api/tasks/${id}`, { method: 'DELETE' }),

  complete: (id: number) =>
    fetchAPI(`/api/tasks/${id}/complete`, { method: 'POST' }),

  reopen: (id: number) =>
    fetchAPI(`/api/tasks/${id}/reopen`, { method: 'POST' }),

  getDueToday: () => fetchAPI<Task[]>('/api/tasks/due-today'),

  getOverdue: () => fetchAPI<Task[]>('/api/tasks/overdue'),
};

// Reminders API
export const remindersAPI = {
  list: (includeCompleted = false) =>
    fetchAPI<Reminder[]>(`/api/reminders/?include_completed=${includeCompleted}`),

  get: (id: number) => fetchAPI<Reminder>(`/api/reminders/${id}`),

  create: (data: ReminderFormData) =>
    fetchAPI<Reminder>('/api/reminders/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  update: (id: number, data: Partial<ReminderFormData>) =>
    fetchAPI<Reminder>(`/api/reminders/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  delete: (id: number) =>
    fetchAPI(`/api/reminders/${id}`, { method: 'DELETE' }),

  complete: (id: number) =>
    fetchAPI(`/api/reminders/${id}/complete`, { method: 'POST' }),

  getUpcoming: (days = 7) =>
    fetchAPI<Reminder[]>(`/api/reminders/upcoming?days=${days}`),
};

// Calendar API
export const calendarAPI = {
  getEvents: (startDate: string, endDate: string) =>
    fetchAPI<CalendarData>(`/api/calendar/?start_date=${startDate}&end_date=${endDate}`),
};

// Settings API
export const settingsAPI = {
  list: () => fetchAPI<AppSetting[]>('/api/settings/'),

  get: (key: string) => fetchAPI<AppSetting>(`/api/settings/${key}`),

  update: (key: string, value: string) =>
    fetchAPI<AppSetting>(`/api/settings/${key}`, {
      method: 'PUT',
      body: JSON.stringify({ value }),
    }),

  getStorageInfo: () => fetchAPI<StorageInfo>('/api/settings/storage/info'),
};

// Tags API
export const tagsAPI = {
  list: () => fetchAPI<Tag[]>('/api/settings/tags'),

  create: (data: { name: string; color?: string }) =>
    fetchAPI<Tag>('/api/settings/tags', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  update: (id: number, data: { name?: string; color?: string }) =>
    fetchAPI<Tag>(`/api/settings/tags/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  delete: (id: number) =>
    fetchAPI(`/api/settings/tags/${id}`, { method: 'DELETE' }),
};

export { ApiError };
