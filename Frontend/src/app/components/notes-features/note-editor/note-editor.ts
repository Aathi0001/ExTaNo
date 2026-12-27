import { Component, EventEmitter, Input, OnInit, Output, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AppIconsComponent } from '../../shared/app-icons';
import { NotesService } from '../../../services/notes.service';
import { NoteBlock, NoteFolder, NoteListItem, NoteTag } from '../../../models/notes.model';

@Component({
  selector: 'app-note-editor',
  standalone: true,
  imports: [CommonModule, FormsModule, AppIconsComponent],
  templateUrl: './note-editor.html',
  styleUrl: './note-editor.scss',
})
export class NoteEditor implements OnInit {
  @Input() noteId: number | null = null;
  @Input() initialFolderId: number | null = null;
  @Output() closed = new EventEmitter<void>();
  @Output() saved = new EventEmitter<void>();

  title = '';
  content = '';
  selectedFolderId: number | null = null;
  selectedColor = '#3A3A3A';
  isPinned = false;
  isLocked = false;
  isLiked = false;

  checklistItems: NoteListItem[] = [];
  selectedTagIds: number[] = [];

  folders: NoteFolder[] = [];
  availableTags: NoteTag[] = [];

  // UI popovers & search
  showColorPicker = false;
  showFolderPicker = false;
  showTagPicker = false;
  showMoreMenu = false;
  folderSearch = '';
  tagSearch = '';
  browseParentId: number | null = null;
  showNewFolderInput = false;
  newFolderName = '';
  creatingFolder = false;

  loading = false;
  saving = false;

  readonly cardColors = ['#3A3A3A', '#FFFFFF', '#FFF2B2', '#F9C5D5', '#BFE3FF', '#E6F463', '#E3C2EB'];

  constructor(private notesService: NotesService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.selectedFolderId = this.initialFolderId;
    this.loadMeta();

    if (this.noteId !== null) {
      this.loadNote(this.noteId);
    }
  }

  get isDarkCanvas(): boolean {
    return this.selectedColor === '#3A3A3A';
  }

  get selectedTags(): NoteTag[] {
    return this.availableTags.filter((t) => this.selectedTagIds.includes(t.id));
  }

  get filteredTags(): NoteTag[] {
    const q = this.tagSearch.trim().toLowerCase();
    if (!q) return this.availableTags;
    return this.availableTags.filter((t) => t.name.toLowerCase().includes(q));
  }

  get currentBrowseFolder(): NoteFolder | undefined {
    return this.folders.find((f) => f.id === this.browseParentId);
  }

  get selectedFolderLabel(): string {
    return this.selectedFolderId ? this.getFolderPath(this.selectedFolderId) : 'No folder';
  }

  get displayedFolders(): NoteFolder[] {
    const q = this.folderSearch.trim().toLowerCase();
    if (q) {
      return this.folders.filter((f) => f.name.toLowerCase().includes(q) || this.getFolderPath(f.id).toLowerCase().includes(q));
    }
    return this.folders.filter((f) => (f.parent_id ?? null) === this.browseParentId);
  }

  get canCreateSubfolderHere(): boolean {
    if (this.browseParentId === null) return true;
    return this.getFolderDepth(this.browseParentId) < 3;
  }

  getFolderDepth(folderId: number): number {
    let depth = 1;
    let current = this.folders.find((f) => f.id === folderId);
    while (current?.parent_id && depth < 3) {
      depth++;
      current = this.folders.find((f) => f.id === current!.parent_id);
    }
    return depth;
  }

  getFolderPath(folderId: number): string {
    const parts: string[] = [];
    let current = this.folders.find((f) => f.id === folderId);
    while (current) {
      parts.unshift(current.name);
      current = current.parent_id ? this.folders.find((f) => f.id === current!.parent_id) : undefined;
    }
    return parts.join(' / ');
  }

  loadMeta(): void {
    this.notesService.getFolders().subscribe({
      next: (res) => { this.folders = res; this.cdr.detectChanges(); },
    });
    this.notesService.getTags().subscribe({
      next: (res) => { this.availableTags = res; this.cdr.detectChanges(); },
    });
  }

  loadNote(id: number): void {
    this.loading = true;
    this.notesService.getNoteDetail(id).subscribe({
      next: (note) => {
        this.title = note.title === 'Untitled' ? '' : note.title;
        this.selectedFolderId = note.folder_id;
        this.selectedColor = note.color || '#3A3A3A';
        this.isPinned = note.is_pinned;
        this.isLocked = note.is_locked;
        this.isLiked = note.is_liked;
        this.selectedTagIds = note.tags.map((t) => t.id);

        const textBlock = note.blocks.find((b) => b.block_type === 'text');
        this.content = textBlock?.content || '';

        const checklistBlock = note.blocks.find((b) => b.block_type === 'checklist');
        this.checklistItems = checklistBlock?.list_items ? checklistBlock.list_items.map((item) => ({ ...item })) : [];

        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => { this.loading = false; this.cdr.detectChanges(); },
    });
  }

  toggleFolderPicker(): void {
    this.showFolderPicker = !this.showFolderPicker;
    this.showColorPicker = false;
    this.showTagPicker = false;
    this.showMoreMenu = false;
  }

  toggleColorPicker(): void {
    this.showColorPicker = !this.showColorPicker;
    this.showFolderPicker = false;
    this.showTagPicker = false;
    this.showMoreMenu = false;
  }

  closePopovers(): void {
    this.showColorPicker = false;
    this.showFolderPicker = false;
    this.showTagPicker = false;
    this.showMoreMenu = false;
    this.showNewFolderInput = false;
    this.newFolderName = '';
  }

  drillIntoFolder(folderId: number): void {
    this.browseParentId = folderId;
    this.showNewFolderInput = false;
    this.newFolderName = '';
  }

  goToFolderParent(): void {
    this.browseParentId = this.currentBrowseFolder?.parent_id ?? null;
    this.showNewFolderInput = false;
    this.newFolderName = '';
  }

  createFolderHere(): void {
    const name = this.newFolderName.trim();
    if (!name || this.creatingFolder || !this.canCreateSubfolderHere) return;

    this.creatingFolder = true;
    this.notesService.createFolder({ name, parent_id: this.browseParentId }).subscribe({
      next: (folder) => {
        this.folders = [...this.folders, folder];
        this.selectedFolderId = folder.id;
        this.newFolderName = '';
        this.showNewFolderInput = false;
        this.creatingFolder = false;
        this.cdr.detectChanges();
      },
      error: () => { this.creatingFolder = false; this.cdr.detectChanges(); },
    });
  }

  toggleTag(tagId: number): void {
    if (this.selectedTagIds.includes(tagId)) {
      this.selectedTagIds = this.selectedTagIds.filter((id) => id !== tagId);
    } else {
      this.selectedTagIds = [...this.selectedTagIds, tagId];
    }
  }

  addChecklistItem(): void {
    this.checklistItems = [...this.checklistItems, { content: '', is_completed: false, position: this.checklistItems.length }];
  }

  removeChecklistItem(index: number): void {
    this.checklistItems = this.checklistItems.filter((_, i) => i !== index);
  }

  selectFolder(folderId: number | null): void {
    this.selectedFolderId = folderId;
    this.showFolderPicker = false;
    this.showNewFolderInput = false;
  }

  selectColor(color: string): void {
    this.selectedColor = color;
    this.showColorPicker = false;
  }

  saveAndClose(): void {
    if (this.saving) return;

    const cleanTitle = this.title.trim() || 'Untitled';
    const blocks: NoteBlock[] = [];

    if (this.content.trim()) {
      blocks.push({ block_type: 'text', content: this.content, position: 0, list_items: [] });
    }

    const validItems = this.checklistItems
      .filter((item) => item.content.trim().length > 0)
      .map((item, idx) => ({ content: item.content.trim(), is_completed: item.is_completed, position: idx }));

    if (validItems.length > 0) {
      blocks.push({ block_type: 'checklist', content: null, position: blocks.length, list_items: validItems });
    }

    if (this.noteId === null && !this.title.trim() && blocks.length === 0) {
      this.closed.emit();
      return;
    }

    this.saving = true;
    const payload = {
      title: cleanTitle,
      folder_id: this.selectedFolderId,
      color: this.selectedColor,
      is_pinned: this.isPinned,
      is_locked: this.isLocked,
      is_liked: this.isLiked,
      tag_ids: this.selectedTagIds,
      blocks,
    };

    const request$ = this.noteId !== null ? this.notesService.updateNote(this.noteId, payload) : this.notesService.createNote(payload);

    request$.subscribe({
      next: () => { this.saving = false; this.saved.emit(); this.cdr.detectChanges(); },
      error: () => { this.saving = false; this.cdr.detectChanges(); },
    });
  }

  deleteCurrentNote(): void {
    this.showMoreMenu = false;
    if (this.noteId === null) {
      this.closed.emit();
      return;
    }
    this.notesService.deleteNote(this.noteId).subscribe({
      next: () => this.saved.emit(),
    });
  }
}