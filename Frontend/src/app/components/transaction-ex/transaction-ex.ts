
import { Component, OnInit, HostListener, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpClientModule } from '@angular/common/http';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { ExpenseService } from '../../services/expense.service';
import { TransactionSummary, TransactionItem, TransactionUpdate } from '../../models/transaction-ex.model';
import { Account } from '../../models/account-ex.model';
import { Category } from '../../models/category-ex.model';
import { PaymentMethod } from '../../models/payment-method-ex.model';

type IconNode = [string, Record<string, string | number>];

@Component({
  selector: 'app-transaction-ex',
  standalone: true,
  imports: [CommonModule, FormsModule, HttpClientModule],
  templateUrl: './transaction-ex.html',
  styleUrl: './transaction-ex.scss'
})
export class TransactionEx implements OnInit {
  summary: TransactionSummary | null = null;
  transactions: TransactionItem[] = [];
  iconNodes: Record<string, IconNode[]> = {};
  currentDate = new Date();
  selectedMonth = this.currentDate.getMonth() + 1;
  selectedYear = this.currentDate.getFullYear();
  months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  years = Array.from({ length: 6 }, (_, i) => this.currentDate.getFullYear() - i);
  skip = 0;
  limit = 20;
  hasMore = true;
  loadingSummary = false;
  loadingTransactions = false;
  errorMessage = '';
  Math = Math;
  iconCache: Record<string, SafeHtml> = {};

  selectedTransaction: TransactionItem | null = null;
showTransactionModal = false;
isEditMode = false;
savingTransaction = false;
deletingTransaction = false;
modalError = '';

accounts: Account[] = [];
categories: Category[] = [];
paymentMethods: PaymentMethod[] = [];

editForm: TransactionUpdate = {};

  constructor(private expenseService: ExpenseService, private http: HttpClient, private sanitizer: DomSanitizer, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
  this.loadIconData();
  this.loadTransactionOptions();
  this.loadData();
}

  get availableMonths(): string[] {
    return this.months.slice(0, this.selectedYear === this.currentDate.getFullYear() ? this.currentDate.getMonth() + 1 : 12);
  }

  loadData(): void {
    this.loadSummary();
    this.resetTransactions();
  }

  loadSummary(): void {
    this.loadingSummary = true;
    this.expenseService.getTransactionSummary(this.selectedMonth, this.selectedYear).subscribe({
      next: data => { this.summary = data; this.loadingSummary = false; this.cdr.detectChanges(); },
      error: () => { this.summary = null; this.loadingSummary = false; this.cdr.detectChanges(); }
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
        if (this.hasMore && document.documentElement.scrollHeight <= window.innerHeight + 400) this.loadTransactions();
      }
    });
  }

  @HostListener('window:scroll')
  onWindowScroll(): void {
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 400) this.loadTransactions();
  }

  onMonthChange(): void {
    this.loadData();
  }

  onYearChange(): void {
    if (this.selectedYear === this.currentDate.getFullYear() && this.selectedMonth > this.currentDate.getMonth() + 1) this.selectedMonth = this.currentDate.getMonth() + 1;
    this.loadData();
  }

    loadIconData(): void { this.http.get<Record<string, IconNode[]>>('assets/icon-nodes.json').subscribe({ next: data => { this.iconNodes = data; this.iconCache = {}; this.cdr.detectChanges(); }, error: error => console.error('Unable to load icon definitions:', error) }); }

  getIconSvg(iconName: string | null): SafeHtml { 
    const name = iconName || 'tag'; 
    if (this.iconCache[name]) 
      return this.iconCache[name]; 
    const nodes = this.iconNodes[name]; 
    if (!nodes) 
      return this.sanitizer.bypassSecurityTrustHtml(''); 
    const allowedTags = ['path', 'circle', 'line', 'polyline', 'polygon', 'rect', 'ellipse']; 
    const allowedAttributes = ['d', 'cx', 'cy', 'r', 'x', 'y', 'x1', 'y1', 'x2', 'y2', 'points', 'width', 'height', 'rx', 'ry', 'transform', 'fill', 'stroke', 'strokeWidth', 'strokeLinecap', 'strokeLinejoin', 'opacity', 'fillRule', 'clipRule']; 
    const elements = nodes.map(([tag, attributes]) => { 
      if (!allowedTags.includes(tag)) 
        return ''; 
      const attrs = Object.entries(attributes).filter(([key]) => allowedAttributes.includes(key)).map(([key, value]) => `${key.replace(/[A-Z]/g, letter => '-' + letter.toLowerCase())}="${String(value).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')}"`).join(' '); 
      return `<${tag} ${attrs}></${tag}>`; }).join(''); 
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${elements}</svg>`; this.iconCache[name] = this.sanitizer.bypassSecurityTrustHtml(svg); return this.iconCache[name]; }



  formatAmount(amount: number): string {
    return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 }).format(amount);
  }

  trackByTransaction(index: number, transaction: TransactionItem): number {
    return transaction.id;
  }


openTransaction(transaction: TransactionItem): void {
  this.selectedTransaction = transaction;
  this.isEditMode = false;
  this.modalError = '';
  this.showTransactionModal = true;
}

closeTransactionModal(): void {
  if (this.savingTransaction || this.deletingTransaction) return;
  this.showTransactionModal = false;
  this.selectedTransaction = null;
  this.isEditMode = false;
  this.modalError = '';
}

enableEditMode(): void {
  if (!this.selectedTransaction) return;

  const transaction = this.selectedTransaction;

  this.editForm = {
    title: transaction.title,
    transaction_type: transaction.transaction_type,
    amount: transaction.amount,
    category_id: this.categories.find(c => c.name === transaction.category_name)?.id ?? null,
    account_id: this.accounts.find(a => a.name === transaction.account_name)?.id ?? 0,
    payment_method_id: this.paymentMethods.find(p => p.name === transaction.payment_method_name)?.id ?? null,
    transaction_date: transaction.transaction_date,
    description: transaction.description,
    reference_number: transaction.reference_number,
    status: transaction.status as 'completed' | 'pending' | 'cancelled'
  };

  this.isEditMode = true;
  this.modalError = '';
}

loadTransactionOptions(): void {
  this.expenseService.getAccounts().subscribe({
    next: response => {
      this.accounts = (response as any).items ?? (response as any).accounts ?? [];
      this.cdr.detectChanges();
    },
    error: () => console.error('Unable to load accounts')
  });

  this.expenseService.getCategories().subscribe({
    next: response => {
      this.categories = response.filter(category => category.is_active);
      this.cdr.detectChanges();
    },
    error: () => console.error('Unable to load categories')
  });

  this.expenseService.getPaymentMethods().subscribe({
    next: response => {
      this.paymentMethods = response.filter(method => method.is_active);
      this.cdr.detectChanges();
    },
    error: () => console.error('Unable to load payment methods')
  });
}

saveTransaction(): void {
  if (!this.selectedTransaction || this.savingTransaction) return;

  if (!this.editForm.title?.trim() || !this.editForm.amount || this.editForm.amount <= 0 || !this.editForm.account_id) {
    this.modalError = 'Please enter a title, valid amount and account.';
    return;
  }

  this.savingTransaction = true;
  this.modalError = '';

  this.expenseService.updateTransaction(this.selectedTransaction.id, this.editForm).subscribe({
    next: updated => {
      this.transactions = this.transactions.map(item => item.id === updated.id ? updated : item);
      this.selectedTransaction = updated;
      this.isEditMode = false;
      this.savingTransaction = false;
      this.loadSummary();
      this.cdr.detectChanges();
    },
    error: error => {
      this.modalError = error.error?.detail || 'Unable to update transaction.';
      this.savingTransaction = false;
      this.cdr.detectChanges();
    }
  });
}

deleteSelectedTransaction(): void {
  if (!this.selectedTransaction || this.deletingTransaction) return;

  if (!confirm('Are you sure you want to delete this transaction?')) return;

  this.deletingTransaction = true;
  this.modalError = '';

  this.expenseService.deleteTransaction(this.selectedTransaction.id).subscribe({
    next: () => {
      this.transactions = this.transactions.filter(item => item.id !== this.selectedTransaction?.id);
      this.closeTransactionModal();
      this.deletingTransaction = false;
      this.loadSummary();
      this.cdr.detectChanges();
    },
    error: error => {
      this.modalError = error.error?.detail || 'Unable to delete transaction.';
      this.deletingTransaction = false;
      this.cdr.detectChanges();
    }
  });
}

getEditDate(): string {
  const value = this.editForm.transaction_date;
  if (!value) return '';

  const date = new Date(value);
  const localDate = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return localDate.toISOString().slice(0, 16);
}
onEditTypeChange(): void {
  const category = this.categories.find(c => c.id === this.editForm.category_id);
  if (category && category.category_type !== this.editForm.transaction_type) this.editForm.category_id = null;
}

}
