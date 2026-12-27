import { Component, OnInit, ChangeDetectorRef, Output, EventEmitter, Input, HostListener } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule } from '@angular/forms';

import { ExpenseService } from '../../../services/expense.service';
import { RecurringTransaction, RecurringTransactionForm } from '../../../models/recurring-transaction-ex.model';
import { Account } from '../../../models/account-ex.model';
import { Category } from '../../../models/category-ex.model';
import { PaymentMethod } from '../../../models/payment-method-ex.model';

import { CreateFab } from '../../shared/create-fab';
import { FormShell } from '../../shared/form-shell';
import { AppIconsComponent } from '../../shared/app-icons';
import { createRecurringTransactionForm, getFieldError } from '../../shared/form-rules';
import { matchesSearch } from '../../shared/search.util';

@Component({
  selector: 'app-recurring-transaction-ex',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, CreateFab, FormShell, AppIconsComponent],
  templateUrl: './recurring-transaction-ex.html',
  styleUrl: './recurring-transaction-ex.scss'
})
export class RecurringTransactionEx implements OnInit {
  @Input() searchQuery = '';
  @Output() back = new EventEmitter<void>();

  @Input() initialMonth?: number;
  @Input() initialYear?: number;

  recurringTransactions: RecurringTransaction[] = [];
  accounts: Account[] = [];
  categories: Category[] = [];
  paymentMethods: PaymentMethod[] = [];

  selectedTab: 'active' | 'inactive' = 'active';
  selectedTransaction: RecurringTransaction | null = null;

  showDetails = false;
  showForm = false;
  isEditing = false;
  editingTransactionId: number | null = null;

  loading = false;
  saving = false;
  errorMessage = '';
  formError = '';
  successMessage = '';

  form = createRecurringTransactionForm();
  getError = (name: string, label: string) => getFieldError(this.form.get(name), label);

  frequencies: Array<'daily' | 'weekly' | 'monthly' | 'yearly'> = ['daily', 'weekly', 'monthly', 'yearly'];

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadRecurringTransactions();
    this.loadAccounts();
    this.loadCategories();
    this.loadPaymentMethods();
  }

  @HostListener('document:keydown.escape')
  onEscape(): void {
    if (this.showDetails && !this.showForm) {
      this.closeDetails();
    }
  }

  get filteredTransactions(): RecurringTransaction[] {
    return this.recurringTransactions.filter(item => {
      const matchesTab = item.is_active === (this.selectedTab === 'active');
      if (!matchesTab) return false;

      return matchesSearch(
        this.searchQuery,
        item.title,
        item.frequency,
        item.category_name,
        item.account_name,
        item.payment_method_name,
        item.description
      );
    });
  }

  get activeCount(): number {
    return this.recurringTransactions.filter(item => item.is_active).length;
  }

  get inactiveCount(): number {
    return this.recurringTransactions.filter(item => !item.is_active).length;
  }

  get activeAccounts(): Account[] {
    return this.accounts.filter(item => item.is_active);
  }

  get activeCategories(): Category[] {
    const selectedType = this.form.controls.transaction_type.value;
    return this.categories.filter(item => item.is_active && item.category_type === selectedType);
  }

  get activePaymentMethods(): PaymentMethod[] {
    return this.paymentMethods.filter(item => item.is_active);
  }

  loadRecurringTransactions(): void {
    this.loading = true;
    this.errorMessage = '';
    this.expenseService.getRecurringTransactions().subscribe({
      next: response => {
        this.recurringTransactions = response;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.errorMessage = 'Unable to load recurring transactions.';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  loadAccounts(): void {
    this.expenseService.getAccounts().subscribe({
      next: response => {
        this.accounts = response.accounts;
        this.cdr.detectChanges();
      },
      error: () => {
        this.errorMessage = 'Unable to load accounts.';
        this.cdr.detectChanges();
      }
    });
  }

  loadCategories(): void {
    this.expenseService.getCategories().subscribe({
      next: response => {
        this.categories = response;
        this.cdr.detectChanges();
      },
      error: () => {
        this.errorMessage = 'Unable to load categories.';
        this.cdr.detectChanges();
      }
    });
  }

  loadPaymentMethods(): void {
    this.expenseService.getPaymentMethods().subscribe({
      next: response => {
        this.paymentMethods = response;
        this.cdr.detectChanges();
      },
      error: () => {
        this.errorMessage = 'Unable to load payment methods.';
        this.cdr.detectChanges();
      }
    });
  }

  openDetails(transaction: RecurringTransaction): void {
    this.selectedTransaction = transaction;
    this.showDetails = true;
    this.errorMessage = '';
  }

  closeDetails(): void {
    this.showDetails = false;
    this.selectedTransaction = null;
  }

  openCreateForm(): void {
    const today = new Date().toISOString().split('T')[0];
    this.isEditing = false;
    this.editingTransactionId = null;
    this.formError = '';
    this.successMessage = '';
    this.form.reset({
      title: '',
      transaction_type: 'expense',
      amount: 0,
      category_id: null,
      account_id: 0,
      payment_method_id: null,
      frequency: 'monthly',
      start_date: today,
      next_due_date: today,
      end_date: null,
      description: null
    });
    this.showForm = true;
  }

  openEditForm(): void {
    if (!this.selectedTransaction) return;
    const item = this.selectedTransaction;
    this.isEditing = true;
    this.editingTransactionId = item.id;
    this.formError = '';
    this.form.reset({
      title: item.title,
      transaction_type: item.transaction_type as 'expense' | 'income',
      amount: item.amount,
      category_id: item.category_id,
      account_id: item.account_id,
      payment_method_id: item.payment_method_id,
      frequency: item.frequency as 'daily' | 'weekly' | 'monthly' | 'yearly',
      start_date: item.start_date,
      next_due_date: item.next_due_date,
      end_date: item.end_date || null,
      description: item.description || null
    });
    this.showDetails = false;
    this.showForm = true;
  }

  onTransactionTypeChange(type: 'expense' | 'income'): void {
    this.form.patchValue({ transaction_type: type, category_id: null });
  }

  closeForm(): void {
    if (this.saving) return;
    this.showForm = false;
    this.isEditing = false;
    this.editingTransactionId = null;
    this.formError = '';
  }

  saveRecurringTransaction(): void {
    this.formError = '';

    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    const raw = this.form.getRawValue();

    if (raw.end_date && raw.end_date < raw.start_date) {
      this.formError = 'End date cannot be before start date.';
      return;
    }

    if (raw.next_due_date < raw.start_date || (raw.end_date && raw.next_due_date > raw.end_date)) {
      this.formError = 'Next due date must be within the recurring date range.';
      return;
    }

    this.saving = true;
    const data: RecurringTransactionForm = {
      ...raw,
      title: raw.title.trim(),
      amount: Number(raw.amount),
      end_date: raw.end_date || null,
      description: raw.description?.trim() || null
    };

    const request = this.isEditing && this.editingTransactionId
      ? this.expenseService.updateRecurringTransaction(this.editingTransactionId, data)
      : this.expenseService.createRecurringTransaction(data);

    request.subscribe({
      next: () => {
        this.saving = false;
        this.successMessage = this.isEditing ? 'Recurring transaction updated successfully.' : 'Recurring transaction created successfully.';
        this.closeForm();
        this.loadRecurringTransactions();
      },
      error: error => {
        this.saving = false;
        this.formError = error.error?.detail || 'Unable to save recurring transaction.';
        this.cdr.detectChanges();
      }
    });
  }

  toggleTransactionStatus(): void {
    if (!this.selectedTransaction) return;
    const item = this.selectedTransaction;
    const action = item.is_active ? 'deactivate' : 'activate';
    if (!confirm(`Are you sure you want to ${action} "${item.title}"?`)) return;

    this.expenseService.updateRecurringTransactionStatus(item.id, { is_active: !item.is_active }).subscribe({
      next: () => {
        this.successMessage = `Recurring transaction ${action}d successfully.`;
        this.closeDetails();
        this.loadRecurringTransactions();
      },
      error: error => {
        this.errorMessage = error.error?.detail || `Unable to ${action} recurring transaction.`;
        this.cdr.detectChanges();
      }
    });
  }
}