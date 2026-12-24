import { Component, EventEmitter, Input, OnChanges, OnInit, Output, SimpleChanges, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { ExpenseService } from '../../../services/expense.service';
import { Account } from '../../../models/account-ex.model';
import { Category } from '../../../models/category-ex.model';
import { PaymentMethod } from '../../../models/payment-method-ex.model';
import { ExpenseTag } from '../../../models/tag-ex.model';
import { TransactionCreate } from '../../../models/transaction-ex.model';

import { FormShell } from '../../shared/form-shell/form-shell';
import { AppIconsComponent } from '../../shared/app-icons';

type TransactionType = 'income' | 'expense';

@Component({
  selector: 'app-create-transaction-ex',
  standalone: true,
  imports: [CommonModule, FormsModule, FormShell, AppIconsComponent],
  templateUrl: './create-transaction-ex.html',
  styleUrl: './create-transaction-ex.scss'
})
export class CreateTransactionEx implements OnInit, OnChanges {
  @Input() open = false;
  @Input() transaction: TransactionCreate | null = null; // null = create, object = edit
  @Output() closed = new EventEmitter<void>();
  @Output() saved = new EventEmitter<void>();

  savingTransaction = false;
  transactionError = '';

  accounts: Account[] = [];
  categories: Category[] = [];
  paymentMethods: PaymentMethod[] = [];
  expenseTags: ExpenseTag[] = [];

  transactionForm: TransactionCreate = this.getEmptyTransactionForm();

  constructor(private expenseService: ExpenseService, private cdr: ChangeDetectorRef) {}

  get isEdit(): boolean {
    return this.transaction !== null;
  }

  ngOnInit(): void {
    this.loadTransactionOptions();
  }

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['open'] && this.open) {
      this.transactionError = '';
      this.transactionForm = this.transaction ? { ...this.transaction } : this.getEmptyTransactionForm();

      if (!this.isEdit && this.accounts.length === 1) {
        this.transactionForm.account_id = this.accounts[0].id;
      }
    }
  }

  getEmptyTransactionForm(): TransactionCreate {
    return {
      title: '',
      transaction_type: 'expense',
      amount: 0,
      category_id: null,
      account_id: 0,
      payment_method_id: null,
      tag_ids: [],
      transaction_date: this.getCurrentLocalDate(),
      description: null,
      reference_number: null,
      status: 'completed'
    };
  }

  getCurrentLocalDate(): string {
    const now = new Date();
    const localDate = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
    return localDate.toISOString().slice(0, 16);
  }

  loadTransactionOptions(): void {
    this.expenseService.getAccounts().subscribe({
      next: response => {
        this.accounts = response.accounts.filter(account => account.is_active);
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
    return this.categories.filter(category => category.category_type === this.transactionForm.transaction_type);
  }

  selectCategory(categoryId: number): void {
    this.transactionForm.category_id = this.transactionForm.category_id === categoryId ? null : categoryId;
  }

  onTransactionTypeChange(type: TransactionType): void {
    this.transactionForm.transaction_type = type;
    this.transactionForm.category_id = null;
  }

  get filteredPaymentMethods(): PaymentMethod[] {
    return this.paymentMethods.filter(
      method => method.account_id === null || method.account_id === this.transactionForm.account_id
    );
  }

  onAccountChange(): void {
    const selectedMethod = this.paymentMethods.find(method => method.id === this.transactionForm.payment_method_id);
    if (selectedMethod && selectedMethod.account_id !== null && selectedMethod.account_id !== this.transactionForm.account_id) {
      this.transactionForm.payment_method_id = null;
    }
  }

  toggleTag(tagId: number): void {
    const selected = this.transactionForm.tag_ids;
    this.transactionForm.tag_ids = selected.includes(tagId)
      ? selected.filter(id => id !== tagId)
      : [...selected, tagId];
  }

  close(): void {
    if (this.savingTransaction) return;
    this.transactionError = '';
    this.closed.emit();
  }

  saveTransaction(): void {
    this.transactionError = '';

    if (!this.transactionForm.title.trim()) {
      this.transactionError = 'Please enter a transaction title.';
      return;
    }
    if (this.transactionForm.amount <= 0) {
      this.transactionError = 'Please enter a valid amount.';
      return;
    }
    if (!this.transactionForm.account_id) {
      this.transactionError = 'Please select an account.';
      return;
    }
    if (!this.transactionForm.transaction_date) {
      this.transactionError = 'Please select a transaction date.';
      return;
    }

    const data: TransactionCreate = {
      ...this.transactionForm,
      title: this.transactionForm.title.trim(),
      description: this.transactionForm.description?.trim() || null,
      reference_number: this.transactionForm.reference_number?.trim() || null
    };

    this.savingTransaction = true;

    this.expenseService.createTransaction(data).subscribe({
      next: () => {
        this.savingTransaction = false;
        this.transactionForm = this.getEmptyTransactionForm();
        this.saved.emit();
        this.cdr.detectChanges();
      },
      error: error => {
        this.savingTransaction = false;
        this.transactionError = error.error?.detail || 'Unable to create transaction. Please try again.';
        this.cdr.detectChanges();
      }
    });
  }
}
