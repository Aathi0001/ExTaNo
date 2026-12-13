
import { Component, OnInit, ChangeDetectorRef, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { ExpenseService } from '../../services/expense.service';
import { ExpenseTag, ExpenseTagForm } from '../../models/tag-ex.model';

@Component({
  selector: 'app-tag-ex',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './tag-ex.html',
  styleUrl: './tag-ex.scss'
})
export class TagEx implements OnInit {
  @Output() back = new EventEmitter<void>();

  tags: ExpenseTag[] = [];
  searchText = '';
  showForm = false;
  isEditing = false;
  editingTagId: number | null = null;

  loading = false;
  saving = false;
  errorMessage = '';
  successMessage = '';

  formData: ExpenseTagForm = this.getEmptyForm();

  colors = ['#E6F463', '#E3C2EB', '#80CBC4', '#FFAB91', '#90CAF9', '#F48FB1', '#CE93D8', '#A5D6A7', '#FFCC80', '#B0BEC5'];

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadTags();
  }

  get filteredTags(): ExpenseTag[] {
    const search = this.searchText.trim().toLowerCase();
    return this.tags.filter(tag => tag.name.toLowerCase().includes(search));
  }

  getEmptyForm(): ExpenseTagForm {
    return { name: '', color: '#E6F463' };
  }

  loadTags(): void {
    this.loading = true;
    this.errorMessage = '';

    this.expenseService.getExpenseTags().subscribe({
      next: response => { this.tags = response; this.loading = false; this.cdr.detectChanges(); },
      error: error => { this.errorMessage = error.error?.detail || 'Unable to load tags.'; this.loading = false; this.cdr.detectChanges(); }
    });
  }

  openCreateForm(): void {
    this.isEditing = false;
    this.editingTagId = null;
    this.formData = this.getEmptyForm();
    this.errorMessage = '';
    this.showForm = true;
  }

  openEditForm(tag: ExpenseTag): void {
    this.isEditing = true;
    this.editingTagId = tag.id;
    this.formData = { name: tag.name, color: tag.color };
    this.errorMessage = '';
    this.showForm = true;
  }

  closeForm(): void {
    this.showForm = false;
    this.formData = this.getEmptyForm();
    this.isEditing = false;
    this.editingTagId = null;
  }

  saveTag(): void {
    if (!this.formData.name.trim()) {
      this.errorMessage = 'Please enter a tag name.';
      return;
    }

    this.saving = true;
    this.errorMessage = '';

    const data = { name: this.formData.name.trim(), color: this.formData.color };
    const request = this.isEditing && this.editingTagId ? this.expenseService.updateExpenseTag(this.editingTagId, data) : this.expenseService.createExpenseTag(data);

    request.subscribe({
      next: () => {
        this.saving = false;
        this.successMessage = this.isEditing ? 'Tag updated successfully.' : 'Tag created successfully.';
        this.closeForm();
        this.loadTags();
        this.cdr.detectChanges();
      },
      error: error => {
        this.saving = false;
        this.errorMessage = error.error?.detail || 'Unable to save tag.';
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
        this.cdr.detectChanges();
      },
      error: error => {
        this.errorMessage = error.error?.detail || 'Unable to delete tag.';
        this.cdr.detectChanges();
      }
    });
  }
}
