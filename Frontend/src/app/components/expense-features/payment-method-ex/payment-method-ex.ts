import { Component, OnInit, ChangeDetectorRef, Output, EventEmitter, Input, HostListener } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule } from '@angular/forms';

import { ExpenseService } from '../../../services/expense.service';
import { PaymentMethod, PaymentMethodForm } from '../../../models/payment-method-ex.model';
import { Account } from '../../../models/account-ex.model';

import { CreateFab } from '../../shared/create-fab';
import { FormShell } from '../../shared/form-shell';
import { AppIconsComponent } from '../../shared/app-icons';
import { createPaymentMethodForm, getFieldError } from '../../shared/form-rules';
import { matchesSearch } from '../../shared/search.util';

@Component({
  selector: 'app-payment-method-ex',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, CreateFab, FormShell, AppIconsComponent],
  templateUrl: './payment-method-ex.html',
  styleUrl: './payment-method-ex.scss'
})
export class PaymentMethodEx implements OnInit {
  @Input() searchQuery = '';
  @Output() back = new EventEmitter<void>();

  paymentMethods: PaymentMethod[] = [];
  accounts: Account[] = [];

  activeCount = 0;
  inactiveCount = 0;
  selectedTab: 'active' | 'inactive' = 'active';
  selectedPaymentMethod: PaymentMethod | null = null;

  showDetails = false;
  showForm = false;
  isEditing = false;
  editingPaymentMethodId: number | null = null;

  loading = false;
  saving = false;
  errorMessage = '';
  formError = '';
  successMessage = '';

  form = createPaymentMethodForm();
  getError = (name: string, label: string) => getFieldError(this.form.get(name), label);

  methodTypes = [
    { label: 'Cash', value: 'cash', icon: 'banknote' },
    { label: 'Credit Card', value: 'credit_card', icon: 'credit-card' },
    { label: 'Debit Card', value: 'debit_card', icon: 'credit-card' },
    { label: 'Bank Transfer', value: 'bank_transfer', icon: 'landmark' },
    { label: 'UPI', value: 'upi', icon: 'smartphone' },
    { label: 'Wallet', value: 'wallet', icon: 'wallet' },
    { label: 'Cheque', value: 'cheque', icon: 'file-text' },
    { label: 'Other', value: 'other', icon: 'circle-dollar-sign' }
  ];

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadPaymentMethods();
    this.loadAccounts();
  }

  @HostListener('document:keydown.escape')
  onEscape(): void {
    if (this.showDetails && !this.showForm) {
      this.closePaymentMethodDetails();
    }
  }

  get filteredPaymentMethods(): PaymentMethod[] {
    return this.paymentMethods.filter(method => {
      const matchesTab = this.selectedTab === 'active' ? method.is_active : !method.is_active;
      if (!matchesTab) return false;

      return matchesSearch(
        this.searchQuery,
        method.name,
        this.getMethodTypeLabel(method.method_type),
        method.account_name,
        method.description
      );
    });
  }

  get activeAccounts(): Account[] {
    return this.accounts.filter(account => account.is_active);
  }

  loadPaymentMethods(): void {
    this.loading = true;
    this.errorMessage = '';
    this.expenseService.getPaymentMethods().subscribe({
      next: (methods) => {
        this.paymentMethods = methods;
        this.activeCount = methods.filter(method => method.is_active).length;
        this.inactiveCount = methods.filter(method => !method.is_active).length;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: (error) => {
        this.errorMessage = error.error?.detail || 'Unable to load payment methods.';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  loadAccounts(): void {
    this.expenseService.getAccounts().subscribe({
      next: (response) => {
        this.accounts = response.accounts;
        this.cdr.detectChanges();
      },
      error: () => {
        this.errorMessage = 'Unable to load accounts.';
        this.cdr.detectChanges();
      }
    });
  }

  openPaymentMethodDetails(method: PaymentMethod): void {
    this.selectedPaymentMethod = method;
    this.showDetails = true;
    this.errorMessage = '';
  }

  closePaymentMethodDetails(): void {
    this.showDetails = false;
    this.selectedPaymentMethod = null;
    this.errorMessage = '';
  }

  openCreateForm(): void {
    this.isEditing = false;
    this.editingPaymentMethodId = null;
    this.formError = '';
    this.successMessage = '';
    this.form.reset({
      name: '',
      method_type: 'cash',
      account_id: null,
      description: null
    });
    this.showForm = true;
  }

  openEditForm(method: PaymentMethod): void {
    this.isEditing = true;
    this.editingPaymentMethodId = method.id;
    this.formError = '';
    this.successMessage = '';
    this.form.reset({
      name: method.name,
      method_type: method.method_type,
      account_id: method.account_id,
      description: method.description
    });
    this.showForm = true;
  }

  editSelectedPaymentMethod(): void {
    if (!this.selectedPaymentMethod) return;
    const method = this.selectedPaymentMethod;
    this.closePaymentMethodDetails();
    this.openEditForm(method);
  }

  closeForm(): void {
    if (this.saving) return;
    this.showForm = false;
    this.editingPaymentMethodId = null;
    this.formError = '';
  }

  savePaymentMethod(): void {
    this.formError = '';

    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    const raw = this.form.getRawValue();
    const data: PaymentMethodForm = {
      ...raw,
      name: raw.name.trim(),
      description: raw.description?.trim() || null
    };

    const editing = this.isEditing;
    const methodId = this.editingPaymentMethodId;
    this.saving = true;

    const request = editing && methodId !== null
      ? this.expenseService.updatePaymentMethod(methodId, data)
      : this.expenseService.createPaymentMethod(data);

    request.subscribe({
      next: () => {
        this.saving = false;
        this.showForm = false;
        this.isEditing = false;
        this.editingPaymentMethodId = null;
        this.successMessage = editing ? 'Payment method updated successfully.' : 'Payment method created successfully.';
        this.loadPaymentMethods();
      },
      error: (error) => {
        this.formError = error.error?.detail || 'Unable to save payment method.';
        this.saving = false;
        this.cdr.detectChanges();
      }
    });
  }

  togglePaymentMethodStatus(method: PaymentMethod): void {
    const newStatus = !method.is_active;
    const action = newStatus ? 'reactivate' : 'deactivate';
    if (!confirm(`Are you sure you want to ${action} "${method.name}"?`)) return;

    this.errorMessage = '';
    this.expenseService.updatePaymentMethodStatus(method.id, { is_active: newStatus }).subscribe({
      next: (updatedMethod) => {
        this.selectedPaymentMethod = updatedMethod;
        this.successMessage = newStatus ? 'Payment method reactivated successfully.' : 'Payment method deactivated successfully.';
        this.loadPaymentMethods();
      },
      error: (error) => {
        this.errorMessage = error.error?.detail || 'Unable to update payment method status.';
        this.cdr.detectChanges();
      }
    });
  }

  getMethodTypeLabel(type: string): string {
    return this.methodTypes.find(item => item.value === type)?.label || type;
  }

  getMethodIcon(type: string): string {
    return this.methodTypes.find(item => item.value === type)?.icon || 'wallet';
  }

  getAccountName(accountId: number | null): string {
    return this.accounts.find(account => account.id === accountId)?.name || 'No linked account';
  }
}