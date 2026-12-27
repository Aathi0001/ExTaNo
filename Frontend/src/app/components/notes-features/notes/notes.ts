import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { BaseLayout } from '../../base-layout/base-layout';
import { AppIconsComponent } from '../../shared/app-icons';
import { CreateFab } from '../../shared/create-fab';
import { RecentNo } from '../recent-no/recent-no';
import { CollectionNo } from '../collection-no/collection-no';
import { TagNo } from '../tag-no/tag-no';
import { NoteEditor } from '../note-editor/note-editor';



type NotesSection = 'recent' | 'collections' | 'manage';
type NotesManageItem = 'tags' | 'folders' | null;

@Component({
  selector: 'app-notes',
  standalone: true,
  imports: [
    CommonModule,
    BaseLayout,
    AppIconsComponent,
    CreateFab,
    RecentNo,
    CollectionNo,
    TagNo,
    NoteEditor,
  ],
  templateUrl: './notes.html',
  styleUrl: './notes.scss',
})
export class Notes {
  activeSection: NotesSection = 'recent';
  activeManageItem: NotesManageItem = null;
  searchQuery = '';
  refreshTrigger = 0;

  // Quick-add FAB menu
  showFabMenu = false;

  // Note Editor state
  showEditor = false;
  selectedNoteId: number | null = null;
  editorFolderId: number | null = null;

  get searchPlaceholder(): string {
    if (this.activeSection === 'collections') {
      return 'Search folders or collections...';
    }
    if (this.activeSection === 'manage') {
      return 'Search tags or folders...';
    }
    return 'Search by notes, collections, or tags...';
  }

  get activeManageTitle(): string {
    if (this.activeManageItem === 'tags') return 'Tags';
    if (this.activeManageItem === 'folders') return 'Folders';
    return '';
  }

  get activeManageSubtitle(): string {
    if (this.activeManageItem === 'tags') return 'Organise and label your notes';
    if (this.activeManageItem === 'folders') return 'Manage your note folders';
    return '';
  }

  selectSection(section: NotesSection): void {
    this.activeSection = section;
    this.activeManageItem = null;
    this.showFabMenu = false;
  }

  onSearchValue(value: string): void {
    this.searchQuery = value;
  }

  selectManageItem(item: NotesManageItem): void {
    this.activeManageItem = item;
  }

  backToManage(): void {
    this.activeManageItem = null;
  }

  toggleFabMenu(): void {
    this.showFabMenu = !this.showFabMenu;
  }

  closeFabMenu(): void {
    this.showFabMenu = false;
  }

  openCreateNote(folderId: number | null = null): void {
    this.selectedNoteId = null;
    this.editorFolderId = folderId;
    this.showEditor = true;
    this.showFabMenu = false;
  }

  openEditNote(noteId: number): void {
    this.selectedNoteId = noteId;
    this.editorFolderId = null;
    this.showEditor = true;
    this.showFabMenu = false;
  }

  closeEditor(): void {
    this.showEditor = false;
    this.selectedNoteId = null;
    this.editorFolderId = null;
  }

  onNoteSaved(): void {
    this.closeEditor();
    this.refreshTrigger++;
  }
}