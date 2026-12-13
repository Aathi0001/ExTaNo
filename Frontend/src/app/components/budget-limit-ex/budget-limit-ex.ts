import { CommonModule } from '@angular/common';
import { Component, EventEmitter, OnInit, Output, ChangeDetectorRef } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ExpenseService } from '../../services/expense.service';
import { Budget, BudgetForm } from '../../models/budget-limit-ex.model';
import { Category } from '../../models/category-ex.model';
import { HttpClient, HttpClientModule } from '@angular/common/http';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';

@Component({
  selector: 'app-budget-limit-ex',
  standalone: true,
  imports: [CommonModule, FormsModule, HttpClientModule],
  templateUrl: './budget-limit-ex.html',
  styleUrl: './budget-limit-ex.scss'
})
export class BudgetLimitEx implements OnInit {
  @Output() back = new EventEmitter<void>();

  categories: Category[] = [];
iconDefinitions: Record<string, any[]> = {};
private iconCache: Record<string, SafeHtml> = {};

  budgets: Budget[] = [];
  selectedBudget: Budget | null = null;

  loading = false;
  saving = false;
  showForm = false;
  editingBudgetId: number | null = null;
  errorMessage = '';
  successMessage = '';

  form: BudgetForm = this.emptyForm();

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef, private http: HttpClient, private sanitizer: DomSanitizer) {}

  ngOnInit(): void {
    this.loadBudgets();
  this.loadCategories();
   this.loadIconDefinitions();
  }
statusFilter: 'active' | 'inactive' = 'active';

loadIconDefinitions(): void {
  this.http.get<Record<string, any[]>>('assets/icons-nodes.json').subscribe({
    next: (data) => { this.iconDefinitions = data; this.iconCache = {}; this.cdr.detectChanges(); },
    error: (error) => console.error('Unable to load icon definitions:', error)
  });
}

get filteredBudgets(): Budget[] {
  return this.budgets.filter(budget => budget.is_active === (this.statusFilter === 'active'));
}

loadCategories(): void {
  this.expenseService.getCategories().subscribe({
    next: (data) => { this.categories = data.filter(category => category.is_active); this.cdr.detectChanges(); },
    error: () => { this.categories = []; this.cdr.detectChanges(); }
  });
}

addCategory(categoryId: number): void {
  if (!this.form.categories.some(category => category.category_id === categoryId)) this.form.categories.push({ category_id: categoryId, allocated_amount: 0 });
}

removeCategory(categoryId: number): void {
  this.form.categories = this.form.categories.filter(category => category.category_id !== categoryId);
}

getCategoryDetails(categoryId: number): Category | undefined {
  return this.categories.find(category => category.id === categoryId);
}

getIconSvg(iconName: string | null): SafeHtml {
  const name = iconName || 'tag';
  if (this.iconCache[name]) return this.iconCache[name];

  const nodes = this.iconDefinitions[name];
  if (!nodes) return this.sanitizer.bypassSecurityTrustHtml('');

  const allowedTags = ['path', 'circle', 'line', 'polyline', 'polygon', 'rect', 'ellipse'];
  const allowedAttributes = ['d', 'cx', 'cy', 'r', 'x', 'y', 'x1', 'y1', 'x2', 'y2', 'points', 'width', 'height', 'rx', 'ry', 'transform', 'fill', 'stroke', 'strokeWidth', 'strokeLinecap', 'strokeLinejoin', 'opacity', 'fillRule', 'clipRule'];

  const elements = nodes.map(([tag, attributes]) => {
    if (!allowedTags.includes(tag)) return '';
    const attrs = Object.entries(attributes).filter(([key]) => allowedAttributes.includes(key)).map(([key, value]) => `${key.replace(/[A-Z]/g, letter => '-' + letter.toLowerCase())}="${String(value).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')}"`).join(' ');
    return `<${tag} ${attrs}></${tag}>`;
  }).join('');

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${elements}</svg>`;

  this.iconCache[name] = this.sanitizer.bypassSecurityTrustHtml(svg);
  return this.iconCache[name];
}

  emptyForm(): BudgetForm {
    const today = new Date();
    const firstDay = new Date(today.getFullYear(), today.getMonth(), 1);
    const lastDay = new Date(today.getFullYear(), today.getMonth() + 1, 0);

    return {
      name: '',
      amount: 0,
      period_type: 'monthly',
      start_date: this.formatDate(firstDay),
      end_date: this.formatDate(lastDay),
      description: '',
      categories: []
    };
  }

  formatDate(date: Date): string {
    return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
  }

  loadBudgets(): void {
    this.loading = true;
    this.errorMessage = '';

    this.expenseService.getBudgets().subscribe({
      next: (response) => {
        this.budgets = response.budgets;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: (error) => {
        this.errorMessage = error.error?.detail || 'Unable to load budgets.';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  openCreateForm(): void {
    this.form = this.emptyForm();
    this.editingBudgetId = null;
    this.errorMessage = '';
    this.showForm = true;
  }

  openDetails(budget: Budget): void {
    this.selectedBudget = budget;
    this.showForm = false;
    this.errorMessage = '';
  }

  openEditForm(): void {
    if (!this.selectedBudget) return;

    const budget = this.selectedBudget;
    this.form = {
      name: budget.name,
      amount: budget.amount,
      period_type: budget.period_type,
      start_date: budget.start_date,
      end_date: budget.end_date,
      description: budget.description || '',
      categories: budget.categories.map(category => ({
        category_id: category.category_id,
        allocated_amount: category.allocated_amount
      }))
    };

    this.editingBudgetId = budget.id;
    this.errorMessage = '';
    this.showForm = true;
  }

  closeForm(): void {
    this.showForm = false;
    this.errorMessage = '';
  }

  saveBudget(): void {
    if (!this.form.name.trim() || this.form.amount <= 0 || !this.form.start_date || !this.form.end_date) {
      this.errorMessage = 'Please enter all required details.';
      return;
    }

    if (this.form.end_date < this.form.start_date) {
      this.errorMessage = 'End date must be after or equal to start date.';
      return;
    }

    if (this.form.categories.some(category => category.allocated_amount <= 0)) { this.errorMessage = 'Please enter a valid allocation for every selected category.'; return; }
if (this.form.categories.reduce((total, category) => total + Number(category.allocated_amount), 0) > this.form.amount) { this.errorMessage = 'Category allocations cannot exceed the budget amount.'; return; }

    this.saving = true;
    this.errorMessage = '';

    const request = this.editingBudgetId
  ? this.expenseService.updateBudget(this.editingBudgetId, { ...this.form, name: this.form.name.trim(), description: this.form.description || null })
  : this.expenseService.createBudget({ ...this.form, name: this.form.name.trim(), description: this.form.description || null });

    request.subscribe({
      next: (budget) => {
        this.saving = false;
        this.showForm = false;
        this.successMessage = this.editingBudgetId ? 'Budget updated successfully.' : 'Budget created successfully.';
        this.selectedBudget = this.editingBudgetId ? budget : null;
        this.loadBudgets();
        this.cdr.detectChanges();
      },
      error: (error) => {
        this.errorMessage = error.error?.detail || 'Unable to save budget.';
        this.saving = false;
        this.cdr.detectChanges();
      }
    });
  }

  toggleBudgetStatus(): void {
    if (!this.selectedBudget) return;

    const budget = this.selectedBudget;
    const newStatus = !budget.is_active;

    this.expenseService.updateBudgetStatus(budget.id, { is_active: newStatus }).subscribe({
      next: (updatedBudget) => {
        this.selectedBudget = updatedBudget;
        this.successMessage = newStatus ? 'Budget activated successfully.' : 'Budget deactivated successfully.';
        this.loadBudgets();
        this.cdr.detectChanges();
      },
      error: (error) => {
        this.errorMessage = error.error?.detail || 'Unable to update budget status.';
        this.cdr.detectChanges();
      }
    });
  }

  closeDetails(): void {
    this.selectedBudget = null;
    this.showForm = false;
    this.errorMessage = '';
    this.successMessage = '';
  }

  get activeBudgetCount(): number {
    return this.budgets.filter(budget => budget.is_active).length;
  }

  get categoryBudgetCount(): number {
    return this.budgets.filter(budget => budget.categories.length > 0).length;
  }

  getPeriodLabel(period: string): string {
    return period.charAt(0).toUpperCase() + period.slice(1);
  }

  clearMessages(): void {
    this.errorMessage = '';
    this.successMessage = '';
  }
  get totalBudgetAmount(): number {
  return this.budgets.reduce((total, budget) => total + Number(budget.amount), 0);
}

get totalAllocatedAmount(): number {
  return this.budgets.reduce((total, budget) => total + this.getAllocatedAmount(budget), 0);
}

getAllocatedAmount(budget: Budget): number {
  return budget.categories.reduce((total, category) => total + Number(category.allocated_amount), 0);
}

getUnallocatedAmount(budget: Budget): number {
  return Math.max(0, Number(budget.amount) - this.getAllocatedAmount(budget));
}

getAllocationPercent(budget: Budget): number {
  return budget.amount > 0 ? Math.min(100, Math.round((this.getAllocatedAmount(budget) / budget.amount) * 100)) : 0;
}
}
