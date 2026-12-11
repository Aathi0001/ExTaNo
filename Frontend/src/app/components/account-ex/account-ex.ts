
import { Component, OnInit, ChangeDetectorRef, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ExpenseService } from '../../services/expense.service';
import { Account, AccountForm } from '../../models/account-ex.model';

@Component({
  selector: 'app-account-ex',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './account-ex.html',
  styleUrl: './account-ex.scss'
})
export class AccountEx implements OnInit {

  // ACCOUNT DATA
  accounts: Account[] = [];

  activeCount = 0;
  inactiveCount = 0;

  // FILTER
  selectedTab: 'active' | 'inactive' = 'active';

  // SELECTED ACCOUNT
  selectedAccount: Account | null = null;

  // MODALS
  showDetails = false;
  showForm = false;

  // FORM STATE
  isEditing = false;
  editingAccountId: number | null = null;

  formData: AccountForm = this.getEmptyForm();

  // REQUEST STATE
  loading = false;
  saving = false;

  // MESSAGES
  errorMessage = '';
  successMessage = '';

  // ACCOUNT TYPES
  accountTypes = [
    { label: 'Cash', value: 'cash' },
    { label: 'Bank Account', value: 'bank' },
    { label: 'Credit Card', value: 'credit_card' },
    { label: 'Debit Card', value: 'debit_card' },
    { label: 'Wallet', value: 'wallet' },
    { label: 'Investment', value: 'investment' },
    { label: 'Other', value: 'other' }
  ];

  @Output() back = new EventEmitter<void>();

  constructor(
    private expenseService: ExpenseService,
    private cdr: ChangeDetectorRef
  ) {}

  // INITIALIZATION

  ngOnInit(): void {
    this.loadAccounts();
  }

  // FILTERED ACCOUNTS

  get filteredAccounts(): Account[] {
    return this.accounts.filter(account =>
      this.selectedTab === 'active'
        ? account.is_active
        : !account.is_active
    );
  }

  // EMPTY FORM

  getEmptyForm(): AccountForm {
    return {
      name: '',
      account_type: 'cash',
      initial_amount: 0,
      currency: 'INR',
      description: null
    };
  }

  // LOAD ACCOUNTS

  loadAccounts(): void {

    this.loading = true;
    this.errorMessage = '';

    this.expenseService.getAccounts().subscribe({

      next: (response) => {

        this.accounts = response.accounts;
        this.activeCount = response.active_count;
        this.inactiveCount = response.inactive_count;

        this.loading = false;

        this.cdr.detectChanges();
      },

      error: (error) => {

        this.errorMessage =
          error.error?.detail || 'Unable to load accounts.';

        this.loading = false;

        this.cdr.detectChanges();
      }

    });
  }

  // OPEN ACCOUNT DETAILS

  openAccountDetails(account: Account): void {

    this.selectedAccount = account;
    this.showDetails = true;
    this.errorMessage = '';
  }

  // CLOSE ACCOUNT DETAILS

  closeAccountDetails(): void {

    this.showDetails = false;
    this.selectedAccount = null;
    this.errorMessage = '';
  }

  // OPEN CREATE FORM

  openCreateForm(): void {

    this.isEditing = false;
    this.editingAccountId = null;

    this.formData = this.getEmptyForm();

    this.errorMessage = '';
    this.successMessage = '';

    this.showForm = true;
  }

  // OPEN EDIT FORM

  openEditForm(account: Account): void {

    this.isEditing = true;
    this.editingAccountId = account.id;

    this.formData = {
      name: account.name,
      account_type: account.account_type,
      initial_amount: account.initial_amount,
      currency: account.currency,
      description: account.description
    };

    this.errorMessage = '';
    this.successMessage = '';

    this.showForm = true;
  }

  // EDIT SELECTED ACCOUNT

  editSelectedAccount(): void {

    if (!this.selectedAccount) {
      return;
    }

    const account = this.selectedAccount;

    this.closeAccountDetails();
    this.openEditForm(account);
  }

  // CLOSE FORM

  closeForm(): void {

    if (this.saving) {
      return;
    }

    this.showForm = false;

    this.formData = this.getEmptyForm();
    this.editingAccountId = null;

    this.errorMessage = '';
  }

  // CREATE / UPDATE ACCOUNT

  saveAccount(): void {

    // VALIDATION

    if (!this.formData.name.trim()) {
      this.errorMessage = 'Please enter an account name.';
      return;
    }

    if (!this.formData.account_type) {
      this.errorMessage = 'Please select an account type.';
      return;
    }

    if (!Number.isFinite(this.formData.initial_amount)) {
      this.errorMessage = 'Please enter a valid opening amount.';
      return;
    }

    // PREPARE DATA

    const data: AccountForm = {
      ...this.formData,
      name: this.formData.name.trim(),
      description: this.formData.description?.trim() || null
    };

    const editing = this.isEditing;
    const accountId = this.editingAccountId;

    this.saving = true;
    this.errorMessage = '';

    // SELECT REQUEST

    const request = editing && accountId !== null
      ? this.expenseService.updateAccount(accountId, data)
      : this.expenseService.createAccount(data);

    request.subscribe({

      next: () => {

        this.saving = false;
        this.showForm = false;

        this.successMessage = editing
          ? 'Account updated successfully.'
          : 'Account created successfully.';

        this.formData = this.getEmptyForm();
        this.editingAccountId = null;
        this.isEditing = false;

        this.cdr.detectChanges();

        // REFRESH ACCOUNT LIST
        this.loadAccounts();
      },

      error: (error) => {

        this.errorMessage =
          error.error?.detail || 'Unable to save account.';

        this.saving = false;

        this.cdr.detectChanges();
      }

    });
  }

  // ACTIVATE / DEACTIVATE ACCOUNT

  toggleAccountStatus(account: Account): void {

    const newStatus = !account.is_active;

    const action = newStatus
      ? 'reactivate'
      : 'deactivate';

    if (!confirm(`Are you sure you want to ${action} "${account.name}"?`)) {
      return;
    }

    this.errorMessage = '';

    this.expenseService.updateAccountStatus(
      account.id,
      { is_active: newStatus }
    ).subscribe({

      next: (updatedAccount) => {

        // UPDATE SELECTED ACCOUNT DETAILS
        this.selectedAccount = updatedAccount;

        this.successMessage = newStatus
          ? 'Account reactivated successfully.'
          : 'Account deactivated successfully.';

        this.cdr.detectChanges();

        // REFRESH ACCOUNT LIST AND COUNTS
        this.loadAccounts();
      },

      error: (error) => {

        this.errorMessage =
          error.error?.detail || 'Unable to update account status.';

        this.cdr.detectChanges();
      }

    });
  }

  // ACCOUNT INITIAL

  getAccountInitial(type: string): string {

    const initials: Record<string, string> = {
      cash: 'C',
      bank: 'B',
      credit_card: 'CC',
      debit_card: 'DC',
      wallet: 'W',
      investment: 'I',
      other: 'O'
    };

    return initials[type] || 'A';
  }

  // ACCOUNT TYPE LABEL

  getAccountTypeLabel(type: string): string {

    return this.accountTypes.find(
      item => item.value === type
    )?.label || type;
  }

  // CURRENCY FORMAT

  formatAmount(amount: number, currency: string): string {

    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency,
      maximumFractionDigits: 2
    }).format(amount);
  }

}

