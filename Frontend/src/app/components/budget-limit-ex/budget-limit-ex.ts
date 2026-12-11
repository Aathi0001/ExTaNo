import { CommonModule } from '@angular/common';
import { Component, EventEmitter, OnInit, Output, ChangeDetectorRef } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ExpenseService } from '../../services/expense.service';
import { Budget, BudgetForm } from '../../models/budget-limit-ex.model';

@Component({
  selector: 'app-budget-limit-ex',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './budget-limit-ex.html',
  styleUrl: './budget-limit-ex.scss'
})
export class BudgetLimitEx implements OnInit {
  @Output() back = new EventEmitter<void>();

  budgets: Budget[] = [];
  selectedBudget: Budget | null = null;

  loading = false;
  saving = false;
  showForm = false;
  editingBudgetId: number | null = null;
  errorMessage = '';
  successMessage = '';

  form: BudgetForm = this.emptyForm();

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadBudgets();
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

    this.saving = true;
    this.errorMessage = '';

    const request = this.editingBudgetId
      ? this.expenseService.updateBudget(this.editingBudgetId, {
          name: this.form.name.trim(),
          amount: this.form.amount,
          period_type: this.form.period_type,
          start_date: this.form.start_date,
          end_date: this.form.end_date,
          description: this.form.description || null
        })
      : this.expenseService.createBudget({
          ...this.form,
          name: this.form.name.trim(),
          description: this.form.description || null,
          categories: []
        });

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
