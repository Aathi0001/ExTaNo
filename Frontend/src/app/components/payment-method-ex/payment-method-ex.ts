
import { Component, OnInit, ChangeDetectorRef, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ExpenseService } from '../../services/expense.service';
import { PaymentMethod, PaymentMethodForm } from '../../models/payment-method-ex.model';
import { Account } from '../../models/account-ex.model';

@Component({
  selector: 'app-payment-method-ex',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './payment-method-ex.html',
  styleUrl: './payment-method-ex.scss'
})
export class PaymentMethodEx implements OnInit {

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

  formData: PaymentMethodForm = this.getEmptyForm();

  loading = false;
  saving = false;

  errorMessage = '';
  successMessage = '';

  methodTypes = [
    { label: 'Cash', value: 'cash' },
    { label: 'Credit Card', value: 'credit_card' },
    { label: 'Debit Card', value: 'debit_card' },
    { label: 'Bank Transfer', value: 'bank_transfer' },
    { label: 'UPI', value: 'upi' },
    { label: 'Wallet', value: 'wallet' },
    { label: 'Cheque', value: 'cheque' },
    { label: 'Other', value: 'other' }
  ];

  @Output() back = new EventEmitter<void>();

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadPaymentMethods();
    this.loadAccounts();
  }

  get filteredPaymentMethods(): PaymentMethod[] {
    return this.paymentMethods.filter(method => this.selectedTab === 'active' ? method.is_active : !method.is_active);
  }

  get activeAccounts(): Account[] {
    return this.accounts.filter(account => account.is_active);
  }

  getEmptyForm(): PaymentMethodForm {
    return { name: '', method_type: 'cash', account_id: null, description: null };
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
    this.formData = this.getEmptyForm();
    this.errorMessage = '';
    this.successMessage = '';
    this.showForm = true;
  }

  openEditForm(method: PaymentMethod): void {
    this.isEditing = true;
    this.editingPaymentMethodId = method.id;
    this.formData = { name: method.name, method_type: method.method_type, account_id: method.account_id, description: method.description };
    this.errorMessage = '';
    this.successMessage = '';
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
    this.formData = this.getEmptyForm();
    this.editingPaymentMethodId = null;
    this.errorMessage = '';
  }

  savePaymentMethod(): void {
    if (!this.formData.name.trim()) {
      this.errorMessage = 'Please enter a payment method name.';
      return;
    }

    if (!this.formData.method_type) {
      this.errorMessage = 'Please select a payment method type.';
      return;
    }

    const data: PaymentMethodForm = { ...this.formData, name: this.formData.name.trim(), description: this.formData.description?.trim() || null };
    const editing = this.isEditing;
    const methodId = this.editingPaymentMethodId;

    this.saving = true;
    this.errorMessage = '';

    const request = editing && methodId !== null
      ? this.expenseService.updatePaymentMethod(methodId, data)
      : this.expenseService.createPaymentMethod(data);

    request.subscribe({
      next: () => {
        this.saving = false;
        this.showForm = false;
        this.successMessage = editing ? 'Payment method updated successfully.' : 'Payment method created successfully.';
        this.formData = this.getEmptyForm();
        this.editingPaymentMethodId = null;
        this.isEditing = false;
        this.cdr.detectChanges();
        this.loadPaymentMethods();
      },
      error: (error) => {
        this.errorMessage = error.error?.detail || 'Unable to save payment method.';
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
        this.cdr.detectChanges();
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

  getMethodInitial(type: string): string {
    const initials: Record<string, string> = { cash: 'C', credit_card: 'CC', debit_card: 'DC', bank_transfer: 'BT', upi: 'U', wallet: 'W', cheque: 'CH', other: 'O' };
    return initials[type] || 'P';
  }

  getAccountName(accountId: number | null): string {
    return this.accounts.find(account => account.id === accountId)?.name || 'No linked account';
  }
}
