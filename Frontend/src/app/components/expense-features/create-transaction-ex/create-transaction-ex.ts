import { Component, EventEmitter, Input, OnChanges, OnInit, Output, SimpleChanges, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, Validators } from '@angular/forms';
import { createTransactionForm, getCurrentLocalDate, getFieldError, TransactionType } from '../../shared/form-rules';

import { ExpenseService } from '../../../services/expense.service';
import { Account } from '../../../models/account-ex.model';
import { Category } from '../../../models/category-ex.model';
import { PaymentMethod } from '../../../models/payment-method-ex.model';
import { ExpenseTag } from '../../../models/tag-ex.model';
import { TransactionCreate } from '../../../models/transaction-ex.model';

import { FormShell } from '../../shared/form-shell';
import { AppIconsComponent } from '../../shared/app-icons';

@Component({
  selector: 'app-create-transaction-ex',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, FormShell, AppIconsComponent],
  templateUrl: './create-transaction-ex.html',
  styleUrl: './create-transaction-ex.scss'
})
export class CreateTransactionEx implements OnInit, OnChanges {
  @Input() open = false;
  @Input() transaction: (TransactionCreate & { id?: number; to_account_id?: number | null }) | null = null;
  @Output() closed = new EventEmitter<void>();
  @Output() saved = new EventEmitter<void>();

  savingTransaction = false;
  transactionError = '';

  accounts: Account[] = [];
  categories: Category[] = [];
  paymentMethods: PaymentMethod[] = [];
  expenseTags: ExpenseTag[] = [];

  form = createTransactionForm();
  getError = (name: string, label: string) => getFieldError(this.form.get(name), label);

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef) {}

  get isEdit(): boolean {
    return Boolean(this.transaction?.id);
  }

  get isTransfer(): boolean {
    return this.form.controls.transaction_type.value === 'transfer';
  }

  get destinationAccounts(): Account[] {
    const fromId = this.form.controls.account_id.value;
    return this.accounts.filter(account => account.id !== fromId);
  }

  ngOnInit(): void {
    this.loadTransactionOptions();
  }

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['open'] && this.open) {
      this.transactionError = '';
      this.form.reset({
        transaction_type: 'expense',
        transaction_date: getCurrentLocalDate(),
        status: 'completed',
        tag_ids: [],
        to_account_id: null
      });

      if (this.transaction) {
        this.form.patchValue({
          ...this.transaction,
          to_account_id: this.transaction.to_account_id ?? null,
          transaction_date: this.toLocalDateTimeInput(this.transaction.transaction_date),
          tag_ids: this.transaction.tag_ids ?? []
        });
      } else if (this.accounts.length === 1) {
        this.form.patchValue({ account_id: this.accounts[0].id });
      }

      this.syncValidators();
    }
  }

  private syncValidators(): void {
    const titleCtrl = this.form.controls.title;
    const toAccCtrl = this.form.controls.to_account_id;

    if (this.isTransfer) {
      titleCtrl.clearValidators();
      toAccCtrl.setValidators([Validators.required, Validators.min(1)]);
    } else {
      titleCtrl.setValidators([Validators.required, Validators.maxLength(200)]);
      toAccCtrl.clearValidators();
    }

    titleCtrl.updateValueAndValidity({ emitEvent: false });
    toAccCtrl.updateValueAndValidity({ emitEvent: false });
  }

  private toLocalDateTimeInput(value?: string | null): string {
    if (!value) return getCurrentLocalDate();
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return value.slice(0, 16);
    const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
    return local.toISOString().slice(0, 16);
  }

  loadTransactionOptions(): void {
    this.expenseService.getAccounts().subscribe({
      next: response => {
        this.accounts = ((response as any).accounts ?? (response as any).items ?? []).filter((a: Account) => a.is_active);
        this.cdr.detectChanges();
      },
      error: () => {
        this.transactionError = 'Unable to load accounts.';
        this.cdr.detectChanges();
      }
    });

    this.expenseService.getCategories().subscribe({
      next: response => {
        this.categories = response.filter(category => category.is_active);
        this.cdr.detectChanges();
      },
      error: () => this.cdr.detectChanges()
    });

    this.expenseService.getPaymentMethods().subscribe({
      next: response => {
        this.paymentMethods = response.filter(method => method.is_active);
        this.cdr.detectChanges();
      },
      error: () => this.cdr.detectChanges()
    });

    this.expenseService.getExpenseTags().subscribe({
      next: response => {
        this.expenseTags = response;
        this.cdr.detectChanges();
      },
      error: () => this.cdr.detectChanges()
    });
  }

  get filteredCategories(): Category[] {
    const type = this.form.controls.transaction_type.value;
    return this.categories.filter(category => category.category_type === type);
  }

  selectCategory(categoryId: number): void {
    const current = this.form.controls.category_id.value;
    this.form.patchValue({ category_id: current === categoryId ? null : categoryId });
  }

  onTransactionTypeChange(type: TransactionType): void {
    this.form.patchValue({
      transaction_type: type,
      category_id: null,
      to_account_id: type === 'transfer' ? this.form.controls.to_account_id.value : null
    });
    this.syncValidators();
  }

  get filteredPaymentMethods(): PaymentMethod[] {
    const accountId = this.form.controls.account_id.value;
    return this.paymentMethods.filter(method => method.account_id === null || method.account_id === accountId);
  }

  onAccountChange(): void {
    const accountId = this.form.controls.account_id.value;

    if (this.isTransfer && this.form.controls.to_account_id.value === accountId) {
      this.form.patchValue({ to_account_id: null });
    }

    const methodId = this.form.controls.payment_method_id.value;
    const selectedMethod = this.paymentMethods.find(method => method.id === methodId);
    if (selectedMethod && selectedMethod.account_id !== null && selectedMethod.account_id !== accountId) {
      this.form.patchValue({ payment_method_id: null });
    }
  }

  toggleTag(tagId: number): void {
    const selected = this.form.controls.tag_ids.value ?? [];
    const next = selected.includes(tagId) ? selected.filter(id => id !== tagId) : [...selected, tagId];
    this.form.patchValue({ tag_ids: next });
  }

  close(): void {
    if (this.savingTransaction) return;
    this.transactionError = '';
    this.closed.emit();
  }

  saveTransaction(): void {
    this.transactionError = '';

    if (this.isTransfer && this.accounts.length < 2) {
      this.transactionError = 'Add at least 2 active accounts to make a transfer.';
      return;
    }

    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    const raw = this.form.getRawValue();
    const fromName = this.accounts.find(a => a.id === raw.account_id)?.name ?? 'Account';
    const toName = this.accounts.find(a => a.id === raw.to_account_id)?.name ?? 'Account';

    const data: TransactionCreate & { to_account_id?: number | null } = {
      ...raw,
      title: this.isTransfer ? `${fromName} → ${toName}` : raw.title.trim(),
      category_id: this.isTransfer ? null : raw.category_id,
      payment_method_id: this.isTransfer ? null : raw.payment_method_id,
      tag_ids: this.isTransfer ? [] : (raw.tag_ids ?? []),
      to_account_id: this.isTransfer ? raw.to_account_id : null,
      description: raw.description?.trim() || null,
      reference_number: raw.reference_number?.trim() || null,
      transaction_date: raw.transaction_date ? new Date(raw.transaction_date).toISOString() : new Date().toISOString()
    } as TransactionCreate & { to_account_id?: number | null };

    this.savingTransaction = true;

    const request = this.isEdit && this.transaction?.id
      ? this.expenseService.updateTransaction(this.transaction.id, data)
      : this.expenseService.createTransaction(data);

    request.subscribe({
      next: () => {
        this.savingTransaction = false;
        this.form.reset();
        this.saved.emit();
        this.cdr.detectChanges();
      },
      error: error => {
        this.savingTransaction = false;
        this.transactionError = error.error?.detail || `Unable to ${this.isEdit ? 'update' : 'create'} transaction. Please try again.`;
        this.cdr.detectChanges();
      }
    });
  }
}