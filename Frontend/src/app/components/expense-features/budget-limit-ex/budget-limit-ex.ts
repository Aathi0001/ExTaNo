import { CommonModule } from '@angular/common';
import { Component, EventEmitter, HostListener, Input, OnInit, Output, ChangeDetectorRef } from '@angular/core';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';

import { ExpenseService } from '../../../services/expense.service';
import { Budget, BudgetForm } from '../../../models/budget-limit-ex.model';
import { Category } from '../../../models/category-ex.model';
import { AppIconsComponent, AppIconsService } from '../../shared/app-icons';
import { CreateFab } from '../../shared/create-fab';
import { FormShell } from '../../shared/form-shell';
import { createBudgetForm, getFieldError } from '../../shared/form-rules';
import { matchesSearch } from '../../shared/search.util';

@Component({
  selector: 'app-budget-limit-ex',
  standalone: true,
  imports: [CommonModule, FormsModule, ReactiveFormsModule, AppIconsComponent, CreateFab, FormShell],
  templateUrl: './budget-limit-ex.html',
  styleUrl: './budget-limit-ex.scss'
})
export class BudgetLimitEx implements OnInit {
  @Input() searchQuery = '';
  @Output() back = new EventEmitter<void>();

  categories: Category[] = [];
  budgets: Budget[] = [];
  selectedBudget: Budget | null = null;
  statusFilter: 'active' | 'inactive' = 'active';

  loading = false;
  saving = false;
  showForm = false;
  editingBudgetId: number | null = null;
  errorMessage = '';
  formError = '';
  successMessage = '';

  form = createBudgetForm();
  allocatedCategories: { category_id: number; allocated_amount: number }[] = [];
  getError = (name: string, label: string) => getFieldError(this.form.get(name), label);

  constructor(
    private expenseService: ExpenseService,
    private iconService: AppIconsService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadBudgets();
    this.loadCategories();
    this.iconService.loadIcons().subscribe(() => this.cdr.detectChanges());
  }

  @HostListener('document:keydown.escape')
  onEscape(): void {
    if (this.selectedBudget && !this.showForm) {
      this.closeDetails();
    }
  }

  get filteredBudgets(): Budget[] {
    return this.budgets.filter(budget => {
      const matchesStatus = budget.is_active === (this.statusFilter === 'active');
      if (!matchesStatus) return false;

      return matchesSearch(this.searchQuery, budget.name, budget.period_type, budget.description);
    });
  }

  get activeBudgetCount(): number {
    return this.budgets.filter(budget => budget.is_active).length;
  }

  get inactiveBudgetCount(): number {
    return this.budgets.length - this.activeBudgetCount;
  }

  get totalBudgetAmount(): number {
    return this.budgets
      .filter(b => b.is_active)
      .reduce((total, budget) => total + Number(budget.amount), 0);
  }

  get totalAllocatedAmount(): number {
    return this.budgets
      .filter(b => b.is_active)
      .reduce((total, budget) => total + this.getAllocatedAmount(budget), 0);
  }

  get totalRemainingAmount(): number {
    return Math.max(0, this.totalBudgetAmount - this.totalAllocatedAmount);
  }

  get totalAllocationPercent(): number {
    return this.totalBudgetAmount > 0
      ? Math.min(100, Math.round((this.totalAllocatedAmount / this.totalBudgetAmount) * 100))
      : 0;
  }

  get formAllocatedTotal(): number {
    return this.allocatedCategories.reduce((total, c) => total + Number(c.allocated_amount || 0), 0);
  }

  get formAllocationPercent(): number {
    const amount = Number(this.form.controls.amount.value || 0);
    return amount > 0 ? Math.min(100, Math.round((this.formAllocatedTotal / amount) * 100)) : 0;
  }

  get formOverBudget(): boolean {
    const amount = Number(this.form.controls.amount.value || 0);
    return amount > 0 && this.formAllocatedTotal > amount;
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

  loadCategories(): void {
    this.expenseService.getCategories().subscribe({
      next: (data) => {
        this.categories = data.filter(category => category.is_active);
        this.cdr.detectChanges();
      },
      error: () => {
        this.categories = [];
        this.cdr.detectChanges();
      }
    });
  }

  addCategory(categoryId: number): void {
    if (!categoryId) return;
    if (!this.allocatedCategories.some(category => category.category_id === categoryId)) {
      this.allocatedCategories.push({ category_id: categoryId, allocated_amount: 0 });
    }
  }

  removeCategory(categoryId: number): void {
    this.allocatedCategories = this.allocatedCategories.filter(category => category.category_id !== categoryId);
  }

  getCategoryDetails(categoryId: number): Category | undefined {
    return this.categories.find(category => category.id === categoryId);
  }

  openCreateForm(): void {
    const today = new Date();
    const firstDay = new Date(today.getFullYear(), today.getMonth(), 1);
    const lastDay = new Date(today.getFullYear(), today.getMonth() + 1, 0);

    this.form.reset({
      name: '',
      amount: 0,
      period_type: 'monthly',
      start_date: this.formatDate(firstDay),
      end_date: this.formatDate(lastDay),
      description: null
    });
    this.allocatedCategories = [];
    this.editingBudgetId = null;
    this.formError = '';
    this.successMessage = '';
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
    this.form.reset({
      name: budget.name,
      amount: budget.amount,
      period_type: budget.period_type as 'weekly' | 'monthly' | 'yearly' | 'custom',
      start_date: budget.start_date,
      end_date: budget.end_date,
      description: budget.description || null
    });
    this.allocatedCategories = budget.categories.map(category => ({
      category_id: category.category_id,
      allocated_amount: category.allocated_amount
    }));

    this.editingBudgetId = budget.id;
    this.formError = '';
    this.showForm = true;
  }

  closeForm(): void {
    if (this.saving) return;
    this.showForm = false;
    this.formError = '';
  }

  closeDetails(): void {
    this.selectedBudget = null;
    this.showForm = false;
    this.errorMessage = '';
  }

  saveBudget(): void {
    this.formError = '';

    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    const raw = this.form.getRawValue();

    if (raw.end_date < raw.start_date) {
      this.formError = 'End date must be on or after the start date.';
      return;
    }

    if (this.allocatedCategories.some(c => Number(c.allocated_amount) <= 0)) {
      this.formError = 'Please enter a valid allocation amount for every selected category.';
      return;
    }

    if (this.formOverBudget) {
      this.formError = 'Category allocations cannot exceed the total budget amount.';
      return;
    }

    this.saving = true;

    const payload: BudgetForm = {
      name: raw.name.trim(),
      amount: Number(raw.amount),
      period_type: raw.period_type,
      start_date: raw.start_date,
      end_date: raw.end_date,
      description: raw.description?.trim() || null,
      categories: this.allocatedCategories
    };

    const request = this.editingBudgetId
      ? this.expenseService.updateBudget(this.editingBudgetId, payload)
      : this.expenseService.createBudget(payload);

    request.subscribe({
      next: (budget) => {
        this.saving = false;
        this.showForm = false;
        this.successMessage = this.editingBudgetId ? 'Budget updated successfully.' : 'Budget created successfully.';
        this.selectedBudget = this.editingBudgetId ? budget : null;
        this.loadBudgets();
      },
      error: (error) => {
        this.formError = error.error?.detail || 'Unable to save budget.';
        this.saving = false;
        this.cdr.detectChanges();
      }
    });
  }

  toggleBudgetStatus(): void {
    if (!this.selectedBudget) return;

    const budget = this.selectedBudget;
    const newStatus = !budget.is_active;
    const action = newStatus ? 'reactivate' : 'deactivate';
    if (!confirm(`Are you sure you want to ${action} "${budget.name}"?`)) return;

    this.expenseService.updateBudgetStatus(budget.id, { is_active: newStatus }).subscribe({
      next: (updatedBudget) => {
        this.selectedBudget = updatedBudget;
        this.successMessage = newStatus ? 'Budget reactivated successfully.' : 'Budget deactivated successfully.';
        this.loadBudgets();
      },
      error: (error) => {
        this.errorMessage = error.error?.detail || 'Unable to update budget status.';
        this.cdr.detectChanges();
      }
    });
  }

  getPeriodLabel(period: string): string {
    return period.charAt(0).toUpperCase() + period.slice(1);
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

  getCategoryPercent(allocated: number, total: number): number {
    return total > 0 ? Math.min(100, (Number(allocated) / Number(total)) * 100) : 0;
  }

  /* Builds a CSS conic-gradient ring chart from the budget's category allocations */
  getDonutGradient(budget: Budget): string {
    if (!budget.amount || budget.categories.length === 0) {
      return `conic-gradient(#383838 0% 100%)`;
    }

    let current = 0;
    const stops: string[] = [];

    for (const cat of budget.categories) {
      const pct = (Number(cat.allocated_amount) / Number(budget.amount)) * 100;
      const end = Math.min(100, current + pct);
      stops.push(`${cat.color || '#E6F463'} ${current}% ${end}%`);
      current = end;
    }

    if (current < 100) {
      stops.push(`#383838 ${current}% 100%`);
    }

    return `conic-gradient(${stops.join(', ')})`;
  }

  clearMessages(): void {
    this.errorMessage = '';
    this.successMessage = '';
  }
}