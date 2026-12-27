/**
 * TypeScript type definitions for Nudgebox
 */

export interface Document {
  id: number;
  filename: string;
  original_filename: string;
  file_size: number;
  file_type: string;
  mime_type?: string;
  title?: string;
  description?: string;
  category?: string;
  extracted_text?: string;
  upload_date: string;
  modified_date: string;
  tags: Tag[];
}

export interface DocumentWithExtractedData extends Document {
  suggested_category?: string;
  detected_dates: string[];
  detected_amounts: string[];
}

export interface InboxEntry {
  id: number;
  title: string;
  content?: string;
  url?: string;
  entry_type: string;
  is_archived: boolean;
  created_date: string;
  modified_date: string;
}

export interface Task {
  id: number;
  title: string;
  description?: string;
  priority: 'low' | 'medium' | 'high';
  status: 'pending' | 'completed';
  due_date?: string;
  completed_date?: string;
  created_date: string;
  modified_date: string;
}

export interface Reminder {
  id: number;
  title: string;
  description?: string;
  remind_at: string;
  is_completed: boolean;
  completed_date?: string;
  document_id?: number;
  task_id?: number;
  created_date: string;
  modified_date: string;
}

export interface Tag {
  id: number;
  name: string;
  color?: string;
  created_date: string;
}

export interface ActivityLog {
  id: number;
  activity_type: string;
  entity_type: string;
  entity_id?: number;
  description: string;
  created_date: string;
}

export interface DashboardStats {
  total_documents: number;
  total_tasks: number;
  total_reminders: number;
  inbox_count: number;
  tasks_due_today: number;
  overdue_tasks: number;
  upcoming_reminders: number;
}

export interface DashboardData {
  stats: DashboardStats;
  tasks_due_today: Task[];
  overdue_tasks: Task[];
  upcoming_reminders: Reminder[];
  recent_documents: Document[];
  recent_activity: ActivityLog[];
}

export interface CalendarEvent {
  id: number;
  title: string;
  type: 'task' | 'reminder';
  date: string;
  is_completed: boolean;
  priority?: string;
}

export interface CalendarData {
  events: CalendarEvent[];
}

export interface AppSetting {
  key: string;
  value?: string;
  value_type: string;
}

export interface StorageInfo {
  total_documents: number;
  total_size_bytes: number;
  total_size_mb: number;
  total_files: number;
  upload_directory: string;
}

// Form types
export interface TaskFormData {
  title: string;
  description?: string;
  priority: 'low' | 'medium' | 'high';
  due_date?: string;
}

export interface InboxFormData {
  title: string;
  content?: string;
  url?: string;
  entry_type: string;
}

export interface ReminderFormData {
  title: string;
  description?: string;
  remind_at: string;
  document_id?: number;
  task_id?: number;
}

export interface DocumentFormData {
  title?: string;
  description?: string;
  category?: string;
}
