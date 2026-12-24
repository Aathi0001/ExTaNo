import { Component } from '@angular/core';
import { Router } from '@angular/router';

import { BaseLayout } from '../../base-layout/base-layout';
import { CreateFab } from '../../shared/create-fab';
import { AppIconsComponent } from '../../shared/app-icons';

import { AccountEx } from '../../account-ex/account-ex';
import { CategoryEx } from '../../category-ex/category-ex';
import { BudgetLimitEx } from '../../budget-limit-ex/budget-limit-ex';
import { PaymentMethodEx } from '../../payment-method-ex/payment-method-ex';
import { RecurringTransactionEx } from '../../recurring-transaction-ex/recurring-transaction-ex';
import { TagEx } from '../../tag-ex/tag-ex';
import { ExpenseOverviewComponent } from '../../expense-overview/expense-overview';
import { TransactionEx } from '../../transaction-ex/transaction-ex';

import { CreateTransactionEx } from '../create-transaction-ex/create-transaction-ex';

type ExpenseSection = 'overview' | 'transactions' | 'manage';

@Component({
  selector: 'app-expense',
  standalone: true,
  imports: [BaseLayout, CreateFab, AppIconsComponent, AccountEx, BudgetLimitEx, CategoryEx, PaymentMethodEx, RecurringTransactionEx, TagEx, ExpenseOverviewComponent, TransactionEx, CreateTransactionEx],
  templateUrl: './expense.html',
  styleUrl: './expense.scss'
})
export class Expense {
  activeSection: ExpenseSection = 'manage';
  activeManageItem: string | null = null;
  searchQuery = '';
  showCreateTransaction = false;

  constructor(private router: Router) {}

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

  onSearchValue(value: string): void {
    this.searchQuery = value;
  }

  onOverviewNavigate(section: 'transactions' | 'recurring'): void {
    if (section === 'transactions') {
      this.selectSection('transactions');
    } else {
      this.selectSection('manage');
      this.selectManageItem('recurring-transaction');
    }
  }

  openCreateTransaction(): void {
    this.showCreateTransaction = true;
  }

  closeCreateTransaction(): void {
    this.showCreateTransaction = false;
  }

  onTransactionSaved(): void {
    this.showCreateTransaction = false;
    this.activeSection = 'transactions';
    this.activeManageItem = null;
  }
}
