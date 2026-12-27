import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AppIconsComponent } from '../../shared/app-icons';
import { NotesService } from '../../../services/notes.service';
import { NoteTag } from '../../../models/notes.model';

@Component({
  selector: 'app-tag-no',
  standalone: true,
  imports: [CommonModule, FormsModule, AppIconsComponent],
  templateUrl: './tag-no.html',
  styleUrl: './tag-no.scss',
})
export class TagNo implements OnInit {
  @Input() searchQuery = '';
  @Output() back = new EventEmitter<void>();

  tags: NoteTag[] = [];
  loading = false;
  saving = false;
  errorMessage = '';

  // Form state
  editingTagId: number | null = null;
  tagName = '';
  selectedColor = '#E6F463';

  readonly colorOptions = [
    '#E6F463',
    '#5CE0D2',
    '#C5B7F8',
    '#F8B7A9',
    '#FDE07B',
    '#BFE3FF',
    '#F9C5D5',
  ];

  constructor(private notesService: NotesService) {}

  ngOnInit(): void {
    this.loadTags();
  }

  get filteredTags(): NoteTag[] {
    const q = this.searchQuery.trim().toLowerCase();
    if (!q) return this.tags;
    return this.tags.filter((t) => t.name.toLowerCase().includes(q));
  }

  loadTags(): void {
    this.loading = true;
    this.notesService.getTags().subscribe({
      next: (res) => {
        this.tags = res;
        this.loading = false;
      },
      error: () => {
        this.loading = false;
      },
    });
  }

  startEdit(tag: NoteTag): void {
    this.editingTagId = tag.id;
    this.tagName = tag.name;
    this.selectedColor = tag.color || '#E6F463';
    this.errorMessage = '';
  }

  cancelEdit(): void {
    this.editingTagId = null;
    this.tagName = '';
    this.selectedColor = '#E6F463';
    this.errorMessage = '';
  }

  saveTag(): void {
    const cleanName = this.tagName.trim();
    if (!cleanName || this.saving) return;

    this.saving = true;
    this.errorMessage = '';

    const request$ =
      this.editingTagId !== null
        ? this.notesService.updateTag(this.editingTagId, {
            name: cleanName,
            color: this.selectedColor,
          })
        : this.notesService.createTag({
            name: cleanName,
            color: this.selectedColor,
          });

    request$.subscribe({
      next: () => {
        this.saving = false;
        this.cancelEdit();
        this.loadTags();
      },
      error: (err) => {
        this.saving = false;
        this.errorMessage = err?.error?.detail || 'Could not save tag';
      },
    });
  }

  deleteTag(tag: NoteTag): void {
    this.notesService.deleteTag(tag.id).subscribe({
      next: () => {
        this.tags = this.tags.filter((t) => t.id !== tag.id);
        if (this.editingTagId === tag.id) {
          this.cancelEdit();
        }
      },
    });
  }
}