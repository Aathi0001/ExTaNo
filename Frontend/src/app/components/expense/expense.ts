
import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { AccountEx } from '../account-ex/account-ex';
import { BudgetLimitEx } from '../budget-limit-ex/budget-limit-ex';

type ExpenseSection = 'overview' | 'transactions' | 'manage';

@Component({
  selector: 'app-expense',
  standalone: true,
  imports: [CommonModule, FormsModule, AccountEx, BudgetLimitEx],
  templateUrl: './expense.html',
  styleUrl: './expense.scss'
})
export class Expense {
  
  constructor(private router: Router) {}
  
  activeSection: ExpenseSection = 'manage';
  activeManageItem: string | null = null;
  searchQuery = '';

  selectSection(section: ExpenseSection): void {
    this.activeSection = section;
    this.activeManageItem = '';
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
}

