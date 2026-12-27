import { Component, OnInit, OnChanges, SimpleChanges, HostListener, ChangeDetectorRef, Input, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { ExpenseService } from '../../../services/expense.service';
import { TransactionSummary, TransactionItem, TransactionCreate } from '../../../models/transaction-ex.model';
import { Account } from '../../../models/account-ex.model';
import { Category } from '../../../models/category-ex.model';
import { PaymentMethod } from '../../../models/payment-method-ex.model';
import { ExpenseTag } from '../../../models/tag-ex.model';

import { AppIconsComponent, AppIconsService } from '../../shared/app-icons';
import { matchesSearch } from '../../shared/search.util';

interface TransactionGroup {
  label: string;
  items: TransactionItem[];
}

@Component({
  selector: 'app-transaction-ex',
  standalone: true,
  imports: [CommonModule, FormsModule, AppIconsComponent],
  templateUrl: './transaction-ex.html',
  styleUrl: './transaction-ex.scss'
})
export class TransactionEx implements OnInit, OnChanges {
  @Input() searchQuery = '';
  @Input() initialMonth?: number;
  @Input() initialYear?: number;
  @Input() refreshTrigger = 0;

  @Output() editTransaction = new EventEmitter<TransactionCreate & { id: number; to_account_id?: number | null }>();


  summary: TransactionSummary | null = null;
  transactions: TransactionItem[] = [];

  currentDate = new Date();
  selectedMonth = this.currentDate.getMonth() + 1;
  selectedYear = this.currentDate.getFullYear();
  months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  shortMonths = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  years = Array.from({ length: 6 }, (_, i) => this.currentDate.getFullYear() - i);

  // Filters
  showFilters = false;
  showDatePicker = false;
  filterSource: 'all' | 'one_time' | 'recurring' = 'all';
  filterType: 'all' | 'expense' | 'income' | 'transfer' = 'all';
  filterAccountId: number | null = null;
  filterCategoryId: number | null = null;
  filterPaymentMethodId: number | null = null;
  filterTagId: number | null = null;
  filterStatus: 'all' | 'completed' | 'pending' | 'cancelled' = 'all';

  skip = 0;
  limit = 20;
  hasMore = true;
  loadingSummary = false;
  loadingTransactions = false;
  errorMessage = '';

  // Details Overlay
  selectedTransaction: TransactionItem | null = null;
  showDetails = false;
  deletingTransaction = false;

  accounts: Account[] = [];
  categories: Category[] = [];
  paymentMethods: PaymentMethod[] = [];
  tags: ExpenseTag[] = [];

  constructor(
    private expenseService: ExpenseService,
    private iconService: AppIconsService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    if (this.initialMonth && this.initialYear) {
      this.selectedMonth = this.initialMonth;
      this.selectedYear = this.initialYear;
    }
    this.iconService.loadIcons().subscribe(() => this.cdr.detectChanges());
    this.loadTransactionOptions();
    this.loadData();
  }

  ngOnChanges(changes: SimpleChanges): void {
    if ((changes['initialMonth'] || changes['initialYear']) && !changes['initialMonth']?.firstChange) {
      if (this.initialMonth && this.initialYear) {
        this.selectedMonth = this.initialMonth;
        this.selectedYear = this.initialYear;
        this.loadData();
      }
    }

    if (changes['refreshTrigger'] && !changes['refreshTrigger'].firstChange) {
      this.loadData();
    }
  }

  @HostListener('document:keydown.escape')
  onEscape(): void {
    if (this.showDetails) this.closeDetails();
    if (this.showFilters) this.showFilters = false;
    if (this.showDatePicker) this.showDatePicker = false;
  }

  @HostListener('window:scroll')
  onWindowScroll(): void {
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 400) {
      this.loadTransactions();
    }
  }

  get availableMonths(): string[] {
    return this.months.slice(0, this.selectedYear === this.currentDate.getFullYear() ? this.currentDate.getMonth() + 1 : 12);
  }

  get shortDateLabel(): string {
    return `${this.shortMonths[this.selectedMonth - 1]} ${this.selectedYear}`;
  }

  get activeFilterCount(): number {
    let count = 0;
    if (this.filterSource !== 'all') count++;
    if (this.filterType !== 'all') count++;
    if (this.filterAccountId !== null) count++;
    if (this.filterCategoryId !== null) count++;
    if (this.filterPaymentMethodId !== null) count++;
    if (this.filterTagId !== null) count++;
    if (this.filterStatus !== 'all') count++;
    return count;
  }

  get filteredTransactions(): TransactionItem[] {
    return this.transactions.filter(tx => {
      if (this.filterSource === 'recurring' && !(tx as any).recurring_transaction_id) return false;
      if (this.filterSource === 'one_time' && (tx as any).recurring_transaction_id) return false;
      if (this.filterType !== 'all' && tx.transaction_type !== this.filterType) return false;
      if (this.filterStatus !== 'all' && tx.status !== this.filterStatus) return false;
      if (this.filterAccountId !== null && (tx as any).account_id !== this.filterAccountId && (tx as any).to_account_id !== this.filterAccountId) return false;
      if (this.filterCategoryId !== null && (tx as any).category_id !== this.filterCategoryId) return false;
      if (this.filterPaymentMethodId !== null && (tx as any).payment_method_id !== this.filterPaymentMethodId) return false;
      if (this.filterTagId !== null && !((tx as any).tags || []).some((t: any) => t.id === this.filterTagId)) return false;

      return matchesSearch(
        this.searchQuery,
        tx.title,
        tx.category_name,
        tx.account_name,
        tx.payment_method_name,
        tx.reference_number,
        tx.description
      );
    });
  }

  /* Groups transactions into Today, Yesterday, or "20 Jun 2026" */
  get groupedTransactions(): TransactionGroup[] {
    const groups: TransactionGroup[] = [];
    const map = new Map<string, TransactionItem[]>();

    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const yesterday = new Date(today);
    yesterday.setDate(yesterday.getDate() - 1);

    for (const tx of this.filteredTransactions) {
      const txDate = new Date(tx.transaction_date);
      txDate.setHours(0, 0, 0, 0);

      let label: string;
      if (txDate.getTime() === today.getTime()) {
        label = 'Today';
      } else if (txDate.getTime() === yesterday.getTime()) {
        label = 'Yesterday';
      } else {
        label = `${txDate.getDate()} ${this.shortMonths[txDate.getMonth()]} ${txDate.getFullYear()}`;
      }

      if (!map.has(label)) {
        map.set(label, []);
        groups.push({ label, items: map.get(label)! });
      }
      map.get(label)!.push(tx);
    }

    return groups;
  }

  filterBySummaryRow(type: 'income' | 'expense' | 'all'): void {
    this.filterType = this.filterType === type ? 'all' : type;
  }

  loadData(): void {
    this.loadSummary();
    this.resetTransactions();
  }

  loadSummary(): void {
    this.loadingSummary = true;
    this.expenseService.getTransactionSummary(this.selectedMonth, this.selectedYear).subscribe({
      next: data => {
        this.summary = data;
        this.loadingSummary = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.summary = null;
        this.loadingSummary = false;
        this.cdr.detectChanges();
      }
    });
  }

  resetTransactions(): void {
    this.transactions = [];
    this.skip = 0;
    this.hasMore = true;
    this.errorMessage = '';
    this.loadTransactions();
  }

  loadTransactions(): void {
    if (this.loadingTransactions || !this.hasMore) return;
    this.loadingTransactions = true;

    this.expenseService.getTransactions(this.selectedMonth, this.selectedYear, this.skip, this.limit).subscribe({
      next: response => {
        this.transactions = [...this.transactions, ...response.items];
        this.hasMore = response.has_more;
        this.skip = response.next_skip ?? this.transactions.length;
        this.loadingTransactions = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.loadingTransactions = false;
        this.errorMessage = 'Unable to load transactions. Please try again.';
        this.cdr.detectChanges();
      }
    });
  }

  loadTransactionOptions(): void {
    this.expenseService.getAccounts().subscribe({
      next: response => {
        this.accounts = ((response as any).items ?? (response as any).accounts ?? []).filter((a: Account) => a.is_active);
        this.cdr.detectChanges();
      },
      error: () => console.error('Unable to load accounts')
    });

    this.expenseService.getCategories().subscribe({
      next: response => {
        this.categories = response.filter(c => c.is_active);
        this.cdr.detectChanges();
      },
      error: () => console.error('Unable to load categories')
    });

    this.expenseService.getPaymentMethods().subscribe({
      next: response => {
        this.paymentMethods = response.filter(m => m.is_active);
        this.cdr.detectChanges();
      },
      error: () => console.error('Unable to load payment methods')
    });

    this.expenseService.getExpenseTags().subscribe({
      next: response => {
        this.tags = response;
        this.cdr.detectChanges();
      },
      error: () => console.error('Unable to load tags')
    });
  }

  onMonthChange(): void {
    this.showDatePicker = false;
    this.loadData();
  }

  onYearChange(): void {
    if (this.selectedYear === this.currentDate.getFullYear() && this.selectedMonth > this.currentDate.getMonth() + 1) {
      this.selectedMonth = this.currentDate.getMonth() + 1;
    }
    this.loadData();
  }

  clearFilters(): void {
    this.filterSource = 'all';
    this.filterType = 'all';
    this.filterAccountId = null;
    this.filterCategoryId = null;
    this.filterPaymentMethodId = null;
    this.filterTagId = null;
    this.filterStatus = 'all';
  }

  openDetails(transaction: TransactionItem): void {
    this.selectedTransaction = transaction;
    this.showDetails = true;
  }

  closeDetails(): void {
    this.showDetails = false;
    this.selectedTransaction = null;
  }

  openEditTransaction(): void {
    if (!this.selectedTransaction) return;
    const tx = this.selectedTransaction as any;

    this.showDetails = false;
    this.editTransaction.emit({
      id: tx.id,
      title: tx.title,
      transaction_type: tx.transaction_type,
      amount: tx.amount,
      category_id: tx.category_id ?? this.categories.find(c => c.name === tx.category_name)?.id ?? null,
      account_id: tx.account_id ?? this.accounts.find(a => a.name === tx.account_name)?.id ?? 0,
      to_account_id: tx.to_account_id ?? null,
      payment_method_id: tx.payment_method_id ?? this.paymentMethods.find(p => p.name === tx.payment_method_name)?.id ?? null,
      transaction_date: tx.transaction_date,
      description: tx.description || null,
      reference_number: tx.reference_number || null,
      status: tx.status,
      tag_ids: (tx.tags || []).map((t: any) => t.id)
    });
  }

  deleteSelectedTransaction(): void {
    if (!this.selectedTransaction || this.deletingTransaction) return;
    if (!confirm(`Are you sure you want to delete "${this.selectedTransaction.title}"?`)) return;
    
    const isTransfer = this.selectedTransaction.transaction_type === 'transfer';
    
    this.deletingTransaction = true;
    this.expenseService.deleteTransaction(this.selectedTransaction.id, isTransfer).subscribe({
      next: () => {
        this.deletingTransaction = false;
        this.closeDetails();
        this.loadData();
      },
      error: () => {
        this.deletingTransaction = false;
        this.errorMessage = 'Unable to delete transaction.';
        this.cdr.detectChanges();
      }
    });
  }

  formatAmount(amount: number): string {
    return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(amount);
  }
}