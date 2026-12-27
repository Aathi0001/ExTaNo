import {
  Component,
  EventEmitter,
  Input,
  OnChanges,
  OnInit,
  Output,
  SimpleChanges,
  ChangeDetectorRef,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { AppIconsComponent } from '../../shared/app-icons';
import { RecentNo } from '../recent-no/recent-no';
import { NotesService } from '../../../services/notes.service';
import { CollectionSummary, NoteCard, NoteFolder } from '../../../models/notes.model';

type SmartCollectionKey = 'pinned' | 'locked' | 'liked';

@Component({
  selector: 'app-collection-no',
  standalone: true,
  imports: [CommonModule, AppIconsComponent, RecentNo],
  templateUrl: './collection-no.html',
  styleUrl: './collection-no.scss',
})
export class CollectionNo implements OnInit, OnChanges {
  @Input() searchQuery = '';
  @Input() refreshTrigger = 0;
  @Output() openNote = new EventEmitter<number>();
  @Output() addNoteInFolder = new EventEmitter<number>();

  summary: CollectionSummary = {
    pinned_count: 0,
    locked_count: 0,
    liked_count: 0,
    archived_count: 0,
    folders: [],
  };

  loading = false;
  expandedCollection: SmartCollectionKey | null = null;

  // Folder detail view
  selectedFolder: NoteFolder | null = null;
  folderNotes: NoteCard[] = [];
  loadingFolderNotes = false;

  constructor(private notesService: NotesService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadSummary();
  }

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['refreshTrigger'] && !changes['refreshTrigger'].firstChange) {
      this.loadSummary();
      if (this.selectedFolder) {
        this.loadFolderNotes(this.selectedFolder.id);
      }
    }
  }

  get filteredFolders(): NoteFolder[] {
    const q = this.searchQuery.trim().toLowerCase();
    if (!q) return this.summary.folders;
    return this.summary.folders.filter((f) => f.name.toLowerCase().includes(q));
  }

  loadSummary(): void {
    this.loading = true;
    this.notesService.getCollectionSummary().subscribe({
      next: (res) => {
        this.summary = res;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.loading = false;
        this.cdr.detectChanges();
      },
    });
  }

  toggleCollection(key: SmartCollectionKey): void {
    this.expandedCollection = this.expandedCollection === key ? null : key;
  }

  openFolder(folder: NoteFolder): void {
    this.selectedFolder = folder;
    this.expandedCollection = null;
    this.loadFolderNotes(folder.id);
  }

  closeFolder(): void {
    this.selectedFolder = null;
    this.folderNotes = [];
  }

  loadFolderNotes(folderId: number): void {
    this.loadingFolderNotes = true;
    this.notesService.getRecentNotes({ folder_id: folderId, limit: 50 }).subscribe({
      next: (res) => {
        this.folderNotes = res.items;
        this.loadingFolderNotes = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.loadingFolderNotes = false;
        this.cdr.detectChanges();
      },
    });
  }

  onNoteClick(noteId: number): void {
    this.openNote.emit(noteId);
  }

  onAddInFolder(): void {
    if (this.selectedFolder) {
      this.addNoteInFolder.emit(this.selectedFolder.id);
    }
  }
}