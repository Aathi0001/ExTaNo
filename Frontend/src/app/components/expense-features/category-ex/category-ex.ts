import { Component, OnInit, ChangeDetectorRef, Input, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormsModule } from '@angular/forms';

import { ExpenseService } from '../../../services/expense.service';
import { Category, CategoryCreate, CategoryUpdate, ColorPalette } from '../../../models/category-ex.model';
import { AppIconsComponent, AppIconsService } from '../../shared/app-icons';
import { CreateFab } from '../../shared/create-fab';
import { FormShell } from '../../shared/form-shell';
import { createCategoryForm, getFieldError } from '../../shared/form-rules';
import { matchesSearch } from '../../shared/search.util';

@Component({
  selector: 'app-category-ex',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, FormsModule, AppIconsComponent, CreateFab, FormShell],
  templateUrl: './category-ex.html',
  styleUrls: ['./category-ex.scss']
})
export class CategoryEx implements OnInit {
  @Input() searchQuery = '';
  @Output() back = new EventEmitter<void>();

  categories: Category[] = [];
  colors: ColorPalette[] = [];
  iconSearch = '';

  selectedType: 'expense' | 'income' = 'expense';
  statusFilter: 'active' | 'inactive' = 'active';

  showForm = false;
  isEditing = false;
  isLoading = false;
  isSaving = false;
  editingId: number | null = null;
  errorMessage = '';
  formError = '';

  form = createCategoryForm();
  getError = (name: string, label: string) => getFieldError(this.form.get(name), label);

  constructor(
    private expenseService: ExpenseService,
    private iconService: AppIconsService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadCategories();
    this.loadColors();
    this.iconService.loadIcons().subscribe(() => this.cdr.detectChanges());
  }

  get activeCount(): number {
    return this.categories.filter(c => c.category_type === this.selectedType && c.is_active).length;
  }

  get inactiveCount(): number {
    return this.categories.filter(c => c.category_type === this.selectedType && !c.is_active).length;
  }

  get filteredCategories(): Category[] {
    return this.categories.filter(category => {
      const matchesType = category.category_type === this.selectedType;
      const matchesStatus = category.is_active === (this.statusFilter === 'active');
      if (!matchesType || !matchesStatus) return false;

      return matchesSearch(this.searchQuery, category.name, category.description);
    });
  }

  get filteredIcons(): string[] {
    return this.iconService.searchIcons(this.iconSearch).slice(0, 12);
  }

  loadCategories(): void {
    this.isLoading = true;
    this.errorMessage = '';
    this.expenseService.getCategories().subscribe({
      next: data => {
        this.categories = data;
        this.isLoading = false;
        this.cdr.detectChanges();
      },
      error: error => {
        this.isLoading = false;
        this.errorMessage = error.error?.detail || 'Unable to load categories.';
        this.cdr.detectChanges();
      }
    });
  }

  loadColors(): void {
    this.expenseService.getCategoryColors().subscribe({
      next: data => {
        this.colors = data;
        this.cdr.detectChanges();
      },
      error: error => {
        this.colors = [];
        console.error('Unable to load category colors:', error);
        this.cdr.detectChanges();
      }
    });
  }

  openCreateForm(): void {
    this.isEditing = false;
    this.editingId = null;
    this.formError = '';
    this.iconSearch = '';
    this.form.reset({
      name: '',
      category_type: this.selectedType,
      icon: 'tag',
      color: this.colors[0]?.hex_code || '#64748B',
      parent_id: null,
      description: null
    });
    this.form.get('category_type')?.enable();
    this.showForm = true;
  }

  openEditForm(category: Category): void {
    this.isEditing = true;
    this.editingId = category.id;
    this.formError = '';
    this.iconSearch = '';
    this.form.reset({
      name: category.name,
      category_type: category.category_type,
      icon: category.icon || 'tag',
      color: category.color || '#64748B',
      parent_id: category.parent_id,
      description: category.description
    });
    this.form.get('category_type')?.disable();
    this.showForm = true;
  }

  selectTypeInForm(type: 'expense' | 'income'): void {
    if (this.isEditing) return;
    this.form.patchValue({ category_type: type });
  }

  selectIcon(icon: string): void {
    this.form.patchValue({ icon });
    this.iconSearch = '';
  }

  selectColor(hex: string): void {
    this.form.patchValue({ color: hex });
  }

  closeForm(): void {
    if (this.isSaving) return;
    this.showForm = false;
    this.formError = '';
    this.iconSearch = '';
  }

  saveCategory(): void {
    this.formError = '';
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    const raw = this.form.getRawValue();
    this.isSaving = true;

    if (this.isEditing && this.editingId !== null) {
      const data: CategoryUpdate = {
        name: raw.name.trim(),
        icon: raw.icon,
        color: raw.color,
        parent_id: raw.parent_id,
        description: raw.description?.trim() || null
      };
      this.expenseService.updateCategory(this.editingId, data).subscribe({
        next: () => {
          this.isSaving = false;
          this.closeForm();
          this.loadCategories();
        },
        error: error => {
          this.isSaving = false;
          this.formError = error.error?.detail || 'Unable to update category.';
          this.cdr.detectChanges();
        }
      });
    } else {
      const data: CategoryCreate = {
        name: raw.name.trim(),
        category_type: raw.category_type,
        icon: raw.icon,
        color: raw.color,
        parent_id: raw.parent_id,
        description: raw.description?.trim() || null
      };
      this.expenseService.createCategory(data).subscribe({
        next: () => {
          this.isSaving = false;
          this.closeForm();
          this.loadCategories();
        },
        error: error => {
          this.isSaving = false;
          this.formError = error.error?.detail || 'Unable to create category.';
          this.cdr.detectChanges();
        }
      });
    }
  }

  changeCategoryStatus(category: Category): void {
    const action = category.is_active ? 'deactivate' : 'activate';
    if (!confirm(`Are you sure you want to ${action} "${category.name}"?`)) return;

    this.expenseService.updateCategoryStatus(category.id, { is_active: !category.is_active }).subscribe({
      next: () => this.loadCategories(),
      error: error => {
        this.errorMessage = error.error?.detail || 'Unable to update category status.';
        this.cdr.detectChanges();
      }
    });
  }
}