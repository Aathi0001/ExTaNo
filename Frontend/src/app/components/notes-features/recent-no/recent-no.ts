import {
  Component,
  EventEmitter,
  Input,
  OnChanges,
  OnInit,
  Output,
  SimpleChanges,
  ChangeDetectorRef
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { AppIconsComponent } from '../../shared/app-icons';
import { NotesService } from '../../../services/notes.service';
import { NoteCard } from '../../../models/notes.model';

@Component({
  selector: 'app-recent-no',
  standalone: true,
  imports: [CommonModule, AppIconsComponent],
  templateUrl: './recent-no.html',
  styleUrl: './recent-no.scss',
})
export class RecentNo implements OnInit, OnChanges {
  @Input() searchQuery = '';
  @Input() refreshTrigger = 0;
  @Input() collectionFilter?: 'pinned' | 'locked' | 'liked' | 'archived';
  @Input() folderId?: number;
  @Output() openNote = new EventEmitter<number>();

  notes: NoteCard[] = [];
  loading = false;
  hasMore = false;
  nextSkip: number | null = null;
  openMenuId: number | null = null;

  constructor(private notesService: NotesService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadNotes(true);
  }

  ngOnChanges(changes: SimpleChanges): void {
    if (
      (changes['searchQuery'] && !changes['searchQuery'].firstChange) ||
      (changes['refreshTrigger'] && !changes['refreshTrigger'].firstChange) ||
      (changes['collectionFilter'] && !changes['collectionFilter'].firstChange) ||
      (changes['folderId'] && !changes['folderId'].firstChange)
    ) {
      this.loadNotes(true);
    }
  }

  loadNotes(reset = false): void {
    if (this.loading) return;
    this.loading = true;
    const skip = reset ? 0 : this.nextSkip ?? 0;

    this.notesService
      .getRecentNotes({
        q: this.searchQuery || undefined,
        filter: this.collectionFilter,
        folder_id: this.folderId,
        skip,
        limit: 20,
      })
      .subscribe({
        next: (res) => {
          this.notes = reset ? res.items : [...this.notes, ...res.items];
          this.hasMore = res.has_more;
          this.nextSkip = res.next_skip;
          this.loading = false;
          this.cdr.detectChanges();
        },
        error: () => {
          this.loading = false;
          this.cdr.detectChanges();
        },
      });
  }

  onCardClick(note: NoteCard): void {
    this.openMenuId = null;
    this.openNote.emit(note.id);
  }

  toggleMenu(event: Event, noteId: number): void {
    event.stopPropagation();
    this.openMenuId = this.openMenuId === noteId ? null : noteId;
  }

  closeMenu(): void {
    this.openMenuId = null;
  }

  togglePin(event: Event, note: NoteCard): void {
    event.stopPropagation();
    this.openMenuId = null;
    this.notesService.updateNote(note.id, { is_pinned: !note.is_pinned }).subscribe({
      next: () => this.loadNotes(true),
    });
  }

  toggleLike(event: Event, note: NoteCard): void {
    event.stopPropagation();
    this.openMenuId = null;
    this.notesService.updateNote(note.id, { is_liked: !note.is_liked }).subscribe({
      next: () => this.loadNotes(true),
    });
  }

  toggleLock(event: Event, note: NoteCard): void {
    event.stopPropagation();
    this.openMenuId = null;
    this.notesService.updateNote(note.id, { is_locked: !note.is_locked }).subscribe({
      next: () => this.loadNotes(true),
    });
  }

  deleteNote(event: Event, note: NoteCard): void {
    event.stopPropagation();
    this.openMenuId = null;
    this.notesService.deleteNote(note.id).subscribe({
      next: () => {
        this.notes = this.notes.filter((n) => n.id !== note.id);
      },
    });
  }

  formatTime(isoDate: string): string {
    const d = new Date(isoDate);
    return d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }).toLowerCase();
  }
}