
import { Component, OnInit, ChangeDetectorRef, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { ExpenseService } from '../../services/expense.service';
import { RecurringTransaction, RecurringTransactionForm } from '../../models/recurring-transaction-ex.model';
import { Account } from '../../models/account-ex.model';
import { Category } from '../../models/category-ex.model';
import { PaymentMethod } from '../../models/payment-method-ex.model';

@Component({
  selector: 'app-recurring-transaction-ex',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './recurring-transaction-ex.html',
  styleUrl: './recurring-transaction-ex.scss'
})
export class RecurringTransactionEx implements OnInit {
  @Output() back = new EventEmitter<void>();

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
  successMessage = '';

  formData: RecurringTransactionForm = this.getEmptyForm();

  frequencies = ['daily', 'weekly', 'monthly', 'yearly'];
  transactionTypes = ['expense', 'income'];

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadRecurringTransactions();
    this.loadAccounts();
    this.loadCategories();
    this.loadPaymentMethods();
  }

  get filteredTransactions(): RecurringTransaction[] {
    return this.recurringTransactions.filter(item => item.is_active === (this.selectedTab === 'active'));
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
    return this.categories.filter(item => item.is_active && item.category_type === this.formData.transaction_type);
  }

  get activePaymentMethods(): PaymentMethod[] {
    return this.paymentMethods.filter(item => item.is_active);
  }

  getEmptyForm(): RecurringTransactionForm {
    const today = new Date().toISOString().split('T')[0];
    return { title: '', transaction_type: 'expense', amount: 0, category_id: null, account_id: 0, payment_method_id: null, frequency: 'monthly', start_date: today, end_date: null, next_due_date: today, description: null };
  }

  loadRecurringTransactions(): void {
    this.loading = true;
    this.errorMessage = '';
    this.expenseService.getRecurringTransactions().subscribe({
      next: response => { this.recurringTransactions = response; this.loading = false; this.cdr.detectChanges(); },
      error: () => { this.errorMessage = 'Unable to load recurring transactions.'; this.loading = false; this.cdr.detectChanges(); }
    });
  }

  loadAccounts(): void {
    this.expenseService.getAccounts().subscribe({
      next: response => { this.accounts = response.accounts; this.cdr.detectChanges(); },
      error: () => { this.errorMessage = 'Unable to load accounts.'; this.cdr.detectChanges(); }
    });
  }

  loadCategories(): void {
    this.expenseService.getCategories().subscribe({
      next: response => { this.categories = response; this.cdr.detectChanges(); },
      error: () => { this.errorMessage = 'Unable to load categories.'; this.cdr.detectChanges(); }
    });
  }

  loadPaymentMethods(): void {
    this.expenseService.getPaymentMethods().subscribe({
      next: response => { this.paymentMethods = response; this.cdr.detectChanges(); },
      error: () => { this.errorMessage = 'Unable to load payment methods.'; this.cdr.detectChanges(); }
    });
  }

  openDetails(transaction: RecurringTransaction): void {
    this.selectedTransaction = transaction;
    this.showDetails = true;
  }

  closeDetails(): void {
    this.showDetails = false;
    this.selectedTransaction = null;
  }

  openCreateForm(): void {
    this.isEditing = false;
    this.editingTransactionId = null;
    this.formData = this.getEmptyForm();
    this.errorMessage = '';
    this.successMessage = '';
    this.showForm = true;
  }

  openEditForm(): void {
    if (!this.selectedTransaction) return;
    const item = this.selectedTransaction;
    this.isEditing = true;
    this.editingTransactionId = item.id;
    this.formData = { title: item.title, transaction_type: item.transaction_type, amount: item.amount, category_id: item.category_id, account_id: item.account_id, payment_method_id: item.payment_method_id, frequency: item.frequency, start_date: item.start_date, end_date: item.end_date, next_due_date: item.next_due_date, description: item.description };
    this.showDetails = false;
    this.showForm = true;
    this.errorMessage = '';
  }

  closeForm(): void {
    this.showForm = false;
    this.formData = this.getEmptyForm();
    this.isEditing = false;
    this.editingTransactionId = null;
  }

  saveRecurringTransaction(): void {
    if (!this.formData.title.trim() || !this.formData.account_id || this.formData.amount <= 0 || !this.formData.start_date || !this.formData.next_due_date) {
      this.errorMessage = 'Please fill in all required fields.';
      return;
    }

    if (this.formData.end_date && this.formData.end_date < this.formData.start_date) {
      this.errorMessage = 'End date cannot be before start date.';
      return;
    }

    if (this.formData.next_due_date < this.formData.start_date || (this.formData.end_date && this.formData.next_due_date > this.formData.end_date)) {
      this.errorMessage = 'Next due date must be within the recurring date range.';
      return;
    }

    this.saving = true;
    this.errorMessage = '';
    const data = { ...this.formData, title: this.formData.title.trim(), description: this.formData.description?.trim() || null };

    const request = this.isEditing && this.editingTransactionId ? this.expenseService.updateRecurringTransaction(this.editingTransactionId, data) : this.expenseService.createRecurringTransaction(data);

    request.subscribe({
      next: () => {
        this.saving = false;
        this.successMessage = this.isEditing ? 'Recurring transaction updated successfully.' : 'Recurring transaction created successfully.';
        this.closeForm();
        this.loadRecurringTransactions();
        this.cdr.detectChanges();
      },
      error: error => {
        this.saving = false;
        this.errorMessage = error.error?.detail || 'Unable to save recurring transaction.';
        this.cdr.detectChanges();
      }
    });
  }

  toggleTransactionStatus(): void {
    if (!this.selectedTransaction) return;
    const item = this.selectedTransaction;
    const action = item.is_active ? 'deactivate' : 'activate';
    if (!confirm(`Are you sure you want to ${action} this recurring transaction?`)) return;

    this.expenseService.updateRecurringTransactionStatus(item.id, { is_active: !item.is_active }).subscribe({
      next: () => {
        this.successMessage = `Recurring transaction ${action}d successfully.`;
        this.closeDetails();
        this.loadRecurringTransactions();
        this.cdr.detectChanges();
      },
      error: error => {
        this.errorMessage = error.error?.detail || `Unable to ${action} recurring transaction.`;
        this.cdr.detectChanges();
      }
    });
  }

  getFrequencyLabel(value: string): string {
    return value.charAt(0).toUpperCase() + value.slice(1);
  }

  getCategoryName(id: number | null): string {
    return this.categories.find(item => item.id === id)?.name || 'Uncategorized';
  }

  getAccountName(id: number): string {
    return this.accounts.find(item => item.id === id)?.name || 'Unknown account';
  }

  getPaymentMethodName(id: number | null): string {
    return this.paymentMethods.find(item => item.id === id)?.name || 'Not linked';
  }
}
