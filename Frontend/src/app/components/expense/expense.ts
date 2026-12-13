import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpClientModule } from '@angular/common/http';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { Router } from '@angular/router';

import { ExpenseService } from '../../services/expense.service';
import { Account } from '../../models/account-ex.model';
import { Category } from '../../models/category-ex.model';
import { PaymentMethod } from '../../models/payment-method-ex.model';
import { ExpenseTag } from '../../models/tag-ex.model';
import { TransactionCreate } from '../../models/transaction-ex.model';

import { AccountEx } from '../account-ex/account-ex';
import { CategoryEx } from '../category-ex/category-ex';
import { BudgetLimitEx } from '../budget-limit-ex/budget-limit-ex';
import { PaymentMethodEx } from '../payment-method-ex/payment-method-ex';
import { RecurringTransactionEx } from '../recurring-transaction-ex/recurring-transaction-ex';
import { TagEx } from '../tag-ex/tag-ex';
import { ExpenseOverviewComponent } from '../expense-overview/expense-overview';
import { TransactionEx } from '../transaction-ex/transaction-ex';

type ExpenseSection = 'overview' | 'transactions' | 'manage';
type TransactionType = 'income' | 'expense';

type IconNode = [string, Record<string, string | number>];

@Component({
  selector: 'app-expense',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    HttpClientModule,
    AccountEx,
    BudgetLimitEx,
    CategoryEx,
    PaymentMethodEx,
    RecurringTransactionEx,
    TagEx,
    ExpenseOverviewComponent,
    TransactionEx
  ],
  templateUrl: './expense.html',
  styleUrl: './expense.scss'
})
export class Expense implements OnInit {

  constructor(
    private router: Router,
    private expenseService: ExpenseService,
    private http: HttpClient,
    private sanitizer: DomSanitizer,
    private cdr: ChangeDetectorRef
  ) {}

  activeSection: ExpenseSection = 'manage';
  activeManageItem: string | null = null;
  searchQuery = '';

  // Create Transaction Modal

  showCreateTransaction = false;
  savingTransaction = false;
  transactionError = '';

  accounts: Account[] = [];
  categories: Category[] = [];
  paymentMethods: PaymentMethod[] = [];
  expenseTags: ExpenseTag[] = [];

  iconNodes: Record<string, IconNode[]> = {};
  iconCache: Record<string, SafeHtml> = {};

  transactionForm: TransactionCreate = this.getEmptyTransactionForm();

  ngOnInit(): void {
    this.loadTransactionOptions();
    this.loadIconData();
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

  // Existing Navigation

  selectSection(section: ExpenseSection): void {
    this.activeSection = section;
    this.activeManageItem = null;
  }

  selectManageItem(item: string): void {
    this.activeManageItem = item;
  }

  backToManage(): void {
    this.activeManageItem = null;
  }

  openAccounts(): void {
    this.router.navigate(['/expense/manage/accounts']);
  }

  onSearch(event: Event): void {
    this.searchQuery = (event.target as HTMLInputElement).value;
  }

  onOverviewNavigate(section: 'transactions' | 'recurring'): void {
    if (section === 'transactions') {
      this.selectSection('transactions');
    } else {
      this.selectSection('manage');
      this.selectManageItem('recurring-transaction');
    }
  }

  // Load Form Options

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

  loadIconData(): void {
    this.http.get<Record<string, IconNode[]>>('assets/icon-nodes.json').subscribe({
      next: response => {
        this.iconNodes = response;
        this.cdr.detectChanges();
      },
      error: () => this.cdr.detectChanges()
    });
  }

  // Category Selection

  get filteredCategories(): Category[] {
    return this.categories.filter(
      category => category.category_type === this.transactionForm.transaction_type
    );
  }

  selectCategory(categoryId: number): void {
    this.transactionForm.category_id =
      this.transactionForm.category_id === categoryId ? null : categoryId;
  }

  onTransactionTypeChange(type: TransactionType): void {
    this.transactionForm.transaction_type = type;
    this.transactionForm.category_id = null;
  }

  // Account and Payment Method

  get filteredPaymentMethods(): PaymentMethod[] {
    return this.paymentMethods.filter(
      method => method.account_id === null ||
        method.account_id === this.transactionForm.account_id
    );
  }

  onAccountChange(): void {
    const selectedMethod = this.paymentMethods.find(
      method => method.id === this.transactionForm.payment_method_id
    );

    if (
      selectedMethod &&
      selectedMethod.account_id !== null &&
      selectedMethod.account_id !== this.transactionForm.account_id
    ) {
      this.transactionForm.payment_method_id = null;
    }
  }

  // Tag Selection

  toggleTag(tagId: number): void {
    const selected = this.transactionForm.tag_ids;

    if (selected.includes(tagId)) {
      this.transactionForm.tag_ids = selected.filter(id => id !== tagId);
    } else {
      this.transactionForm.tag_ids = [...selected, tagId];
    }
  }

  // Category Icon Rendering

  getIconSvg(iconName: string | null): SafeHtml {
    const name = iconName || 'tag';

    if (this.iconCache[name]) {
      return this.iconCache[name];
    }

    const nodes = this.iconNodes[name] || this.iconNodes['tag'] || [];

    const allowedTags = ['path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse'];
    const allowedAttributes = [
      'd', 'cx', 'cy', 'r', 'x', 'y', 'width', 'height',
      'rx', 'ry', 'x1', 'x2', 'y1', 'y2', 'points',
      'fill', 'stroke', 'stroke-width', 'stroke-linecap',
      'stroke-linejoin', 'transform'
    ];

    const content = nodes
      .filter(([tag]) => allowedTags.includes(tag))
      .map(([tag, attributes]) => {
        const attrs = Object.entries(attributes)
          .filter(([key]) => allowedAttributes.includes(
            key.replace(/[A-Z]/g, letter => `-${letter.toLowerCase()}`)
          ))
          .map(([key, value]) => {
            const attr = key.replace(/[A-Z]/g, letter => `-${letter.toLowerCase()}`);
            return `${attr}="${String(value).replace(/&/g, '&amp;').replace(/"/g, '&quot;')}"`;
          })
          .join(' ');

        return `<${tag} ${attrs}></${tag}>`;
      })
      .join('');

    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${content}</svg>`;

    this.iconCache[name] = this.sanitizer.bypassSecurityTrustHtml(svg);
    return this.iconCache[name];
  }

  // Modal Controls

  openCreateTransaction(): void {
    this.transactionForm = this.getEmptyTransactionForm();
    this.transactionError = '';
    this.showCreateTransaction = true;

    if (this.accounts.length === 1) {
      this.transactionForm.account_id = this.accounts[0].id;
    }
  }

  closeCreateTransaction(): void {
    if (this.savingTransaction) return;

    this.showCreateTransaction = false;
    this.transactionError = '';
  }

  // Create Transaction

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
        this.showCreateTransaction = false;
        this.transactionForm = this.getEmptyTransactionForm();

        // Show the transactions section after successful creation.
        this.activeSection = 'transactions';
        this.activeManageItem = null;

        this.cdr.detectChanges();
      },
      error: error => {
        this.savingTransaction = false;
        this.transactionError =
          error.error?.detail || 'Unable to create transaction. Please try again.';
        this.cdr.detectChanges();
      }
    });
  }
}