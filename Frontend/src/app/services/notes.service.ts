import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import {
  CollectionSummary,
  NoteCreatePayload,
  NoteDetail,
  NoteFolder,
  NoteFolderPayload,
  NoteListResponse,
  NoteTag,
  NoteUpdatePayload,
} from '../models/notes.model';

@Injectable({
  providedIn: 'root',
})
export class NotesService {
  private readonly baseUrl = `${environment.apiUrl}/notes`;

  constructor(private http: HttpClient) {}

  // --- Recent & Notes CRUD ---
  getRecentNotes(options: {
    q?: string;
    filter?: 'pinned' | 'locked' | 'liked' | 'archived';
    folder_id?: number;
    tag_id?: number;
    skip?: number;
    limit?: number;
  } = {}): Observable<NoteListResponse> {
    let params = new HttpParams();
    if (options.q?.trim()) params = params.set('q', options.q.trim());
    if (options.filter) params = params.set('filter', options.filter);
    if (options.folder_id !== undefined) params = params.set('folder_id', options.folder_id);
    if (options.tag_id !== undefined) params = params.set('tag_id', options.tag_id);
    if (options.skip !== undefined) params = params.set('skip', options.skip);
    if (options.limit !== undefined) params = params.set('limit', options.limit);

    return this.http.get<NoteListResponse>(`${this.baseUrl}/recent`, { params });
  }

  getNoteDetail(noteId: number): Observable<NoteDetail> {
    return this.http.get<NoteDetail>(`${this.baseUrl}/${noteId}`);
  }

  createNote(payload: NoteCreatePayload): Observable<NoteDetail> {
    return this.http.post<NoteDetail>(`${this.baseUrl}/`, payload);
  }

  updateNote(noteId: number, payload: NoteUpdatePayload): Observable<NoteDetail> {
    return this.http.put<NoteDetail>(`${this.baseUrl}/${noteId}`, payload);
  }

  deleteNote(noteId: number): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(`${this.baseUrl}/${noteId}`);
  }

  // --- Collections & Folders ---
  getCollectionSummary(): Observable<CollectionSummary> {
    return this.http.get<CollectionSummary>(`${this.baseUrl}/collections/summary`);
  }

  getFolders(): Observable<NoteFolder[]> {
    return this.http.get<NoteFolder[]>(`${this.baseUrl}/collections/folders`);
  }

  createFolder(payload: NoteFolderPayload): Observable<NoteFolder> {
    return this.http.post<NoteFolder>(`${this.baseUrl}/collections/folders`, payload);
  }

  updateFolder(folderId: number, payload: Partial<NoteFolderPayload>): Observable<NoteFolder> {
    return this.http.put<NoteFolder>(`${this.baseUrl}/collections/folders/${folderId}`, payload);
  }

  deleteFolder(folderId: number): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(`${this.baseUrl}/collections/folders/${folderId}`);
  }

  // --- Tags ---
  getTags(): Observable<NoteTag[]> {
    return this.http.get<NoteTag[]>(`${this.baseUrl}/tags/`);
  }

  createTag(payload: { name: string; color?: string | null }): Observable<NoteTag> {
    return this.http.post<NoteTag>(`${this.baseUrl}/tags/`, payload);
  }

  updateTag(tagId: number, payload: { name?: string; color?: string | null }): Observable<NoteTag> {
    return this.http.put<NoteTag>(`${this.baseUrl}/tags/${tagId}`, payload);
  }

  deleteTag(tagId: number): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/tags/${tagId}`);
  }
}