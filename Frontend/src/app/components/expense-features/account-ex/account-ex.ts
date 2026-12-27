import { Component, OnInit, ChangeDetectorRef, Output, EventEmitter, HostListener, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule } from '@angular/forms';

import { ExpenseService } from '../../../services/expense.service';
import { Account, AccountForm, AccountTypeOption, CurrencyOption } from '../../../models/account-ex.model';

import { CreateFab } from '../../shared/create-fab';
import { FormShell } from '../../shared/form-shell';
import { AppIconsComponent } from '../../shared/app-icons';
import { createAccountForm, getFieldError } from '../../shared/form-rules';
import { matchesSearch } from '../../shared/search.util'; 

@Component({
  selector: 'app-account-ex',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, CreateFab, FormShell, AppIconsComponent],
  templateUrl: './account-ex.html',
  styleUrl: './account-ex.scss'
})
export class AccountEx implements OnInit {
  @Output() back = new EventEmitter<void>();

  accounts: Account[] = [];
  activeCount = 0;
  inactiveCount = 0;
  selectedTab: 'active' | 'inactive' = 'active';
  selectedAccount: Account | null = null;

  showDetails = false;
  showForm = false;
  isEditing = false;
  editingAccountId: number | null = null;

  loading = false;
  saving = false;
  errorMessage = '';
  formError = '';
  successMessage = '';

  form = createAccountForm();
  getError = (name: string, label: string) => getFieldError(this.form.get(name), label);

  accountTypes: AccountTypeOption[] = [];
  currencies: CurrencyOption[] = [];

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadAccounts();
  }

  @HostListener('document:keydown.escape')
  onEscape(): void {
    if (this.showDetails) {
      this.closeAccountDetails();
    }
  }

  @Input() searchQuery = '';

  get filteredAccounts(): Account[] {
    return this.accounts.filter(account => {
      const matchesTab = this.selectedTab === 'active' ? account.is_active : !account.is_active;
      if (!matchesTab) return false;

      return matchesSearch(
        this.searchQuery,
        account.name,
        this.getAccountTypeLabel(account.account_type),
        account.description
      );
    });
  }

  loadAccounts(): void {
    this.loading = true;
    this.errorMessage = '';

    this.expenseService.getAccounts().subscribe({
      next: response => {
        this.accounts = response.accounts;
        this.activeCount = response.active_count;
        this.inactiveCount = response.inactive_count;
        this.accountTypes = response.account_types;
        this.currencies = response.currencies;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: error => {
        this.errorMessage = error.error?.detail || 'Unable to load accounts.';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  openAccountDetails(account: Account): void {
    this.selectedAccount = account;
    this.showDetails = true;
    this.errorMessage = '';
  }

  closeAccountDetails(): void {
    this.showDetails = false;
    this.selectedAccount = null;
    this.errorMessage = '';
  }

  openCreateForm(): void {
    this.isEditing = false;
    this.editingAccountId = null;
    this.formError = '';
    this.successMessage = '';
    this.form.reset({
      name: '',
      account_type: this.accountTypes[0]?.value || '',
      initial_amount: 0,
      currency: this.currencies[0]?.code || '',
      description: null,
    });
    this.showForm = true;
  }

  openEditForm(account: Account): void {
    this.isEditing = true;
    this.editingAccountId = account.id;
    this.formError = '';
    this.successMessage = '';
    this.form.reset({
      name: account.name,
      account_type: account.account_type,
      initial_amount: account.initial_amount,
      currency: account.currency,
      description: account.description,
    });
    this.showForm = true;
  }

  editSelectedAccount(): void {
    if (!this.selectedAccount) return;
    const account = this.selectedAccount;
    this.closeAccountDetails();
    this.openEditForm(account);
  }

  closeForm(): void {
    if (this.saving) return;
    this.showForm = false;
    this.editingAccountId = null;
    this.formError = '';
  }

  saveAccount(): void {
    this.formError = '';

    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    const raw = this.form.getRawValue();
    const data: AccountForm = {
      ...raw,
      name: raw.name.trim(),
      description: raw.description?.trim() || null
    };

    const editing = this.isEditing;
    const accountId = this.editingAccountId;
    this.saving = true;

    const request = editing && accountId !== null
      ? this.expenseService.updateAccount(accountId, data)
      : this.expenseService.createAccount(data);

    request.subscribe({
      next: () => {
        this.saving = false;
        this.showForm = false;
        this.isEditing = false;
        this.editingAccountId = null;
        this.successMessage = editing ? 'Account updated successfully.' : 'Account created successfully.';
        this.loadAccounts();
      },
      error: error => {
        this.formError = error.error?.detail || 'Unable to save account.';
        this.saving = false;
        this.cdr.detectChanges();
      }
    });
  }

  toggleAccountStatus(account: Account): void {
    const newStatus = !account.is_active;
    const action = newStatus ? 'reactivate' : 'deactivate';
    if (!confirm(`Are you sure you want to ${action} "${account.name}"?`)) return;

    this.errorMessage = '';
    this.expenseService.updateAccountStatus(account.id, { is_active: newStatus }).subscribe({
      next: updatedAccount => {
        this.selectedAccount = updatedAccount;
        this.successMessage = newStatus ? 'Account reactivated successfully.' : 'Account deactivated successfully.';
        this.loadAccounts();
      },
      error: error => {
        this.errorMessage = error.error?.detail || 'Unable to update account status.';
        this.cdr.detectChanges();
      }
    });
  }

  getAccountIcon(type: string): string {
    return this.accountTypes.find(item => item.value === type)?.icon || 'wallet';
  }

  getAccountTypeLabel(type: string): string {
    return this.accountTypes.find(item => item.value === type)?.label || type;
  }

  formatAmount(amount: number, currency: string): string {
    return new Intl.NumberFormat('en-IN', { style: 'currency', currency, maximumFractionDigits: 2 }).format(amount);
  }
}