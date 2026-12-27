import { Component, OnInit, ChangeDetectorRef, Output, EventEmitter, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule } from '@angular/forms';

import { ExpenseService } from '../../../services/expense.service';
import { ExpenseTag, ExpenseTagForm } from '../../../models/tag-ex.model';
import { CreateFab } from '../../shared/create-fab';
import { FormShell } from '../../shared/form-shell';
import { AppIconsComponent } from '../../shared/app-icons';
import { createTagForm, getFieldError } from '../../shared/form-rules';
import { matchesSearch } from '../../shared/search.util';

@Component({
  selector: 'app-tag-ex',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, CreateFab, FormShell, AppIconsComponent],
  templateUrl: './tag-ex.html',
  styleUrl: './tag-ex.scss'
})
export class TagEx implements OnInit {
  @Input() searchQuery = '';
  @Output() back = new EventEmitter<void>();

  tags: ExpenseTag[] = [];
  showForm = false;
  isEditing = false;
  editingTagId: number | null = null;

  loading = false;
  saving = false;
  errorMessage = '';
  formError = '';
  successMessage = '';

  form = createTagForm();
  getError = (name: string, label: string) => getFieldError(this.form.get(name), label);

  colors = ['#E6F463', '#E3C2EB', '#80CBC4', '#FFAB91', '#90CAF9', '#F48FB1', '#CE93D8', '#A5D6A7', '#FFCC80', '#B0BEC5'];

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadTags();
  }

  get filteredTags(): ExpenseTag[] {
    return this.tags.filter(tag => matchesSearch(this.searchQuery, tag.name));
  }

  loadTags(): void {
    this.loading = true;
    this.errorMessage = '';

    this.expenseService.getExpenseTags().subscribe({
      next: response => {
        this.tags = response;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: error => {
        this.errorMessage = error.error?.detail || 'Unable to load tags.';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  openCreateForm(): void {
    this.isEditing = false;
    this.editingTagId = null;
    this.formError = '';
    this.successMessage = '';
    this.form.reset({ name: '', color: '#E6F463' });
    this.showForm = true;
  }

  openEditForm(tag: ExpenseTag): void {
    this.isEditing = true;
    this.editingTagId = tag.id;
    this.formError = '';
    this.successMessage = '';
    this.form.reset({ name: tag.name, color: tag.color || '#E6F463' });
    this.showForm = true;
  }

  selectColor(color: string): void {
    this.form.patchValue({ color });
  }

  closeForm(): void {
    if (this.saving) return;
    this.showForm = false;
    this.isEditing = false;
    this.editingTagId = null;
    this.formError = '';
  }

  saveTag(): void {
    this.formError = '';
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    const raw = this.form.getRawValue();
    const data: ExpenseTagForm = {
      name: raw.name.trim(),
      color: raw.color
    };

    this.saving = true;
    const request = this.isEditing && this.editingTagId
      ? this.expenseService.updateExpenseTag(this.editingTagId, data)
      : this.expenseService.createExpenseTag(data);

    request.subscribe({
      next: () => {
        this.saving = false;
        this.successMessage = this.isEditing ? 'Tag updated successfully.' : 'Tag created successfully.';
        this.closeForm();
        this.loadTags();
      },
      error: error => {
        this.saving = false;
        this.formError = error.error?.detail || 'Unable to save tag.';
        this.cdr.detectChanges();
      }
    });
  }

  deleteTag(tag: ExpenseTag): void {
    if (!confirm(`Are you sure you want to delete "${tag.name}"?`)) return;

    this.expenseService.deleteExpenseTag(tag.id).subscribe({
      next: () => {
        this.successMessage = 'Tag deleted successfully.';
        this.loadTags();
      },
      error: error => {
        this.errorMessage = error.error?.detail || 'Unable to delete tag.';
        this.cdr.detectChanges();
      }
    });
  }
}