
import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpClientModule } from '@angular/common/http';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';

import { ExpenseService } from '../../services/expense.service';
import { Category, CategoryCreate, CategoryUpdate, ColorPalette } from '../../models/category-ex.model';

type IconNode = [string, Record<string, string | number>];

@Component({
  selector: 'app-category-ex',
  standalone: true,
  imports: [CommonModule, FormsModule, HttpClientModule],
  templateUrl: './category-ex.html',
  styleUrls: ['./category-ex.scss']
})
export class CategoryEx implements OnInit {
  categories: Category[] = [];
  colors: ColorPalette[] = [];

  iconNames: string[] = [];
  iconNodes: Record<string, IconNode[]> = {};
  iconTags: Record<string, string[]> = {};
  iconCache: Record<string, SafeHtml> = {};

  iconSearch = '';

  selectedType: 'expense' | 'income' = 'expense';
  statusFilter: 'active' | 'inactive' = 'active';
  searchTerm = '';

  showForm = false;
  isEditing = false;
  isLoading = false;
  isSaving = false;
  editingId: number | null = null;

  errorMessage = '';

  formData: CategoryCreate = this.getEmptyForm();

  constructor(private expenseService: ExpenseService, private http: HttpClient, private sanitizer: DomSanitizer, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadCategories();
    this.loadColors();
    this.loadIconData();
  }

  get filteredCategories(): Category[] {
    return this.categories.filter(category => category.category_type === this.selectedType && category.is_active === (this.statusFilter === 'active') && category.name.toLowerCase().includes(this.searchTerm.toLowerCase()));
  }

  get filteredIcons(): string[] {
  const search = this.iconSearch.trim().toLowerCase();
  if (!search) return [];
  return this.iconNames.filter(icon => icon.toLowerCase().includes(search) || (this.iconTags[icon] || []).some(tag => tag.toLowerCase().includes(search)));
}

  getEmptyForm(): CategoryCreate {
    return { name: '', category_type: 'expense', icon: 'tag', color: '#64748B', parent_id: null, description: null };
  }

  loadCategories(): void {
    this.isLoading = true;
    this.expenseService.getCategories().subscribe({
      next: data => { this.categories = data; this.isLoading = false; this.cdr.detectChanges(); },
      error: error => { this.isLoading = false; this.errorMessage = error.error?.detail || 'Unable to load categories'; this.cdr.detectChanges(); }
    });
  }

  loadColors(): void {
    this.expenseService.getCategoryColors().subscribe({
      next: data => { this.colors = data; this.cdr.detectChanges(); },
      error: error => { this.colors = []; console.error('Unable to load category colors:', error); this.cdr.detectChanges(); }
    });
  }

  loadIconData(): void {
    this.http.get<Record<string, IconNode[]>>('assets/icon-nodes.json').subscribe({
      next: data => { this.iconNodes = data; this.iconCache = {}; this.updateIconNames(); },
      error: error => console.error('Unable to load icon definitions:', error)
    });

    this.http.get<Record<string, string[]>>('assets/tags.json').subscribe({
      next: data => { this.iconTags = data; this.updateIconNames(); },
      error: error => console.error('Unable to load icon tags:', error)
    });
  }

  updateIconNames(): void {
    this.iconNames = Object.keys(this.iconTags).filter(icon => !!this.iconNodes[icon]);
    this.cdr.detectChanges();
  }

  getIconSvg(iconName: string | null): SafeHtml {
    const name = iconName || 'tag';

    if (this.iconCache[name]) return this.iconCache[name];

    const nodes = this.iconNodes[name];
    if (!nodes) return this.sanitizer.bypassSecurityTrustHtml('');

    const allowedTags = ['path', 'circle', 'line', 'polyline', 'polygon', 'rect', 'ellipse'];
    const allowedAttributes = ['d', 'cx', 'cy', 'r', 'x', 'y', 'x1', 'y1', 'x2', 'y2', 'points', 'width', 'height', 'rx', 'ry', 'transform', 'fill', 'stroke', 'strokeWidth', 'strokeLinecap', 'strokeLinejoin', 'opacity', 'fillRule', 'clipRule'];

    const elements = nodes.map(([tag, attributes]) => {
      if (!allowedTags.includes(tag)) return '';

      const attrs = Object.entries(attributes)
        .filter(([key]) => allowedAttributes.includes(key))
        .map(([key, value]) => {
          const attrName = key.replace(/[A-Z]/g, letter => '-' + letter.toLowerCase());
          const attrValue = String(value).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
          return `${attrName}="${attrValue}"`;
        }).join(' ');

      return `<${tag} ${attrs}></${tag}>`;
    }).join('');

    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${elements}</svg>`;

    this.iconCache[name] = this.sanitizer.bypassSecurityTrustHtml(svg);
    return this.iconCache[name];
  }

  openCreateForm(): void {
    this.isEditing = false;
    this.editingId = null;
    this.formData = this.getEmptyForm();
    this.formData.category_type = this.selectedType;
    this.iconSearch = '';
    this.errorMessage = '';
    this.showForm = true;
  }

  openEditForm(category: Category): void {
    this.isEditing = true;
    this.editingId = category.id;
    this.formData = { name: category.name, category_type: category.category_type, icon: category.icon || 'tag', color: category.color || '#64748B', parent_id: category.parent_id, description: category.description };
    this.iconSearch = '';
    this.errorMessage = '';
    this.showForm = true;
  }

  selectIcon(icon: string): void {
    this.formData.icon = icon;
    this.iconSearch = '';
  }

  closeForm(): void {
    this.showForm = false;
    this.errorMessage = '';
    this.iconSearch = '';
  }

  saveCategory(): void {
    if (!this.formData.name.trim()) { this.errorMessage = 'Category name is required'; return; }

    this.isSaving = true;
    this.errorMessage = '';

    if (this.isEditing && this.editingId !== null) {
      const data: CategoryUpdate = { name: this.formData.name.trim(), icon: this.formData.icon, color: this.formData.color, parent_id: this.formData.parent_id, description: this.formData.description };
      this.expenseService.updateCategory(this.editingId, data).subscribe({
        next: () => { this.isSaving = false; this.closeForm(); this.loadCategories(); this.cdr.detectChanges(); },
        error: error => { this.isSaving = false; this.errorMessage = error.error?.detail || 'Unable to update category'; this.cdr.detectChanges(); }
      });
    } else {
      const data: CategoryCreate = { ...this.formData, name: this.formData.name.trim() };
      this.expenseService.createCategory(data).subscribe({
        next: () => { this.isSaving = false; this.closeForm(); this.loadCategories(); this.cdr.detectChanges(); },
        error: error => { this.isSaving = false; this.errorMessage = error.error?.detail || 'Unable to create category'; this.cdr.detectChanges(); }
      });
    }
  }

  changeCategoryStatus(category: Category): void {
    const data = { is_active: !category.is_active };
    this.expenseService.updateCategoryStatus(category.id, data).subscribe({
      next: () => { this.loadCategories(); this.cdr.detectChanges(); },
      error: error => { this.errorMessage = error.error?.detail || 'Unable to update category status'; this.cdr.detectChanges(); }
    });
  }
}
