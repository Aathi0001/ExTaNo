import { Component } from '@angular/core';
import { Router } from '@angular/router';

import { BaseLayout } from '../../base-layout/base-layout';
import { CreateFab } from '../../shared/create-fab';
import { AppIconsComponent } from '../../shared/app-icons';

import { AccountEx } from '../account-ex/account-ex';
import { CategoryEx } from '../category-ex/category-ex';
import { BudgetLimitEx } from '../budget-limit-ex/budget-limit-ex';
import { PaymentMethodEx } from '../payment-method-ex/payment-method-ex';
import { RecurringTransactionEx } from '../recurring-transaction-ex/recurring-transaction-ex';
import { TagEx } from '../tag-ex/tag-ex';
import { OverviewEx } from '../overview-ex/overview-ex';
import { TransactionEx } from '../transaction-ex/transaction-ex';
import { CreateTransactionEx } from '../create-transaction-ex/create-transaction-ex';
import { TransactionCreate } from '../../../models/transaction-ex.model';

type ExpenseSection = 'overview' | 'transactions' | 'manage';

@Component({
  selector: 'app-expense',
  standalone: true,
  imports: [BaseLayout, CreateFab, AppIconsComponent, AccountEx, BudgetLimitEx, CategoryEx, PaymentMethodEx, RecurringTransactionEx, TagEx, OverviewEx, TransactionEx, CreateTransactionEx],
  templateUrl: './expense.html',
  styleUrl: './expense.scss'
})
export class Expense {
  activeSection: ExpenseSection = 'overview'; // changed from 'manage'
  activeManageItem: string | null = null;
  searchQuery = '';

  showCreateTransaction = false;
  transactionToEdit: (TransactionCreate & { id?: number }) | null = null;
  refreshTrigger = 0;

  selectedMonth = new Date().getMonth() + 1;
  selectedYear = new Date().getFullYear();

  constructor(private router: Router) {}

  get activeManageTitle(): string {
    const titles: Record<string, string> = {
      'accounts': 'Accounts',
      'budget-limit': 'Budget Limits',
      'category': 'Categories',
      'payment-method': 'Payment Methods',
      'recurring-transaction': 'Recurring Transactions',
      'ex-tag': 'Tags'
    };
    return this.activeManageItem ? titles[this.activeManageItem] : '';
  }

  get activeManageSubtitle(): string {
    const subtitles: Record<string, string> = {
      'accounts': 'Manage your wallets and bank accounts',
      'budget-limit': 'Set spending limits and track them',
      'category': 'Organise income and expenses',
      'payment-method': 'Manage cash, UPI and card methods',
      'recurring-transaction': 'Manage scheduled transactions',
      'ex-tag': 'Organise and label your transactions'
    };
    return this.activeManageItem ? subtitles[this.activeManageItem] : '';
  }

  get searchPlaceholder(): string {
    if (this.activeSection === 'overview') {
      return 'Search expenses, transactions and budgets';
    }
    if (this.activeSection === 'transactions') {
      return 'Search transactions';
    }
    if (this.activeSection === 'manage') {
      const placeholders: Record<string, string> = {
        'accounts': 'Search accounts',
        'budget-limit': 'Search budget limits',
        'category': 'Search categories',
        'payment-method': 'Search payment methods',
        'recurring-transaction': 'Search recurring transactions',
        'ex-tag': 'Search tags'
      };
      return this.activeManageItem
        ? placeholders[this.activeManageItem] || 'Search'
        : 'Search manage options';
    }
    return 'Search';
  }

  selectSection(section: ExpenseSection): void {
    this.activeSection = section;
    this.activeManageItem = null;
    this.searchQuery = '';
  }

  selectManageItem(item: string): void {
    this.activeManageItem = item;
    this.searchQuery = '';
  }

  backToManage(): void {
    this.activeManageItem = null;
    this.searchQuery = '';
  }

  openAccounts(): void {
    this.router.navigate(['/expense/manage/accounts']);
  }

  onSearchValue(value: string): void {
    this.searchQuery = value;
  }

  onOverviewNavigate(event: { target: 'transactions' | 'recurring'; month: number; year: number }): void {
    this.selectedMonth = event.month;
    this.selectedYear = event.year;
    this.searchQuery = '';

    if (event.target === 'transactions') {
      this.activeSection = 'transactions';
      this.activeManageItem = null;
    } else {
      this.activeSection = 'manage';
      this.activeManageItem = 'recurring-transaction';
    }
  }

  openCreateTransaction(): void {
    this.transactionToEdit = null;
    this.showCreateTransaction = true;
  }

  openEditTransaction(tx: TransactionCreate & { id: number }): void {
    this.transactionToEdit = tx;
    this.showCreateTransaction = true;
  }

  closeCreateTransaction(): void {
    this.showCreateTransaction = false;
    this.transactionToEdit = null;
  }

  onTransactionSaved(): void {
    this.showCreateTransaction = false;
    this.transactionToEdit = null;
    this.activeSection = 'transactions';
    this.activeManageItem = null;
    this.refreshTrigger++;
  }
}