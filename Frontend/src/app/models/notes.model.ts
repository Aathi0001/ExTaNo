export interface NoteTag {
  id: number;
  name: string;
  color: string | null;
  created_at?: string;
}

export interface NoteListItem {
  id?: number;
  content: string;
  is_completed: boolean;
  position: number;
}

export interface NoteAttachment {
  id: number;
  file_name: string;
  file_path: string;
  file_type: string;
  mime_type: string | null;
  file_size: number;
}

export interface NoteBlock {
  id?: number;
  block_type: 'text' | 'checklist' | 'image' | 'file' | 'drawing' | string;
  content: string | null;
  position: number;
  list_items: NoteListItem[];
  attachments?: NoteAttachment[];
}

export interface NoteCard {
  id: number;
  folder_id: number | null;
  group_id: number | null;
  title: string;
  note_type: string;
  color: string | null;
  is_pinned: boolean;
  is_locked: boolean;
  is_liked: boolean;
  is_archived: boolean;
  preview: string | null;
  thumbnail_url: string | null;
  tags: NoteTag[];
  created_at: string;
  updated_at: string;
}

export interface NoteListResponse {
  items: NoteCard[];
  has_more: boolean;
  next_skip: number | null;
}

export interface NoteDetail {
  id: number;
  folder_id: number | null;
  group_id: number | null;
  title: string;
  note_type: string;
  color: string | null;
  position: number;
  is_pinned: boolean;
  is_locked: boolean;
  is_liked: boolean;
  is_archived: boolean;
  blocks: NoteBlock[];
  tags: NoteTag[];
  created_at: string;
  updated_at: string;
}

export interface NoteCreatePayload {
  title: string;
  note_type?: string;
  folder_id?: number | null;
  group_id?: number | null;
  color?: string | null;
  is_pinned?: boolean;
  is_locked?: boolean;
  is_liked?: boolean;
  tag_ids?: number[];
  blocks?: NoteBlock[];
}

export interface NoteUpdatePayload {
  title?: string;
  note_type?: string;
  folder_id?: number | null;
  group_id?: number | null;
  color?: string | null;
  is_pinned?: boolean;
  is_locked?: boolean;
  is_liked?: boolean;
  is_archived?: boolean;
  tag_ids?: number[];
  blocks?: NoteBlock[];
}

export interface NoteFolder {
  id: number;
  group_id: number | null;
  parent_id: number | null;
  name: string;
  description: string | null;
  color: string | null;
  position: number;
  is_locked: boolean;
  is_archived: boolean;
  note_count: number;
  created_at: string;
  updated_at: string;
}

export interface CollectionSummary {
  pinned_count: number;
  locked_count: number;
  liked_count: number;
  archived_count: number;
  folders: NoteFolder[];
}

export interface NoteFolderPayload {
  name: string;
  description?: string | null;
  color?: string | null;
  group_id?: number | null;
  parent_id?: number | null;
  position?: number;
  is_locked?: boolean;
  is_archived?: boolean;
}