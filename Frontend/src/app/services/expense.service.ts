
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { Account, AccountForm, AccountStatusUpdate, AccountListResponse } from '../models/account-ex.model';

import { Budget, BudgetForm, BudgetStatusUpdate, BudgetListResponse } from '../models/budget-limit-ex.model';

@Injectable({
  providedIn: 'root'
})
export class ExpenseService {
  private apiUrl = 'http://127.0.0.1:8000/api/expenses';

  constructor(private http: HttpClient) {}

  getAccounts(): Observable<AccountListResponse> {
    return this.http.get<AccountListResponse>(`${this.apiUrl}/accounts/`);
  }

  getAccount(accountId: number): Observable<Account> {
    return this.http.get<Account>(`${this.apiUrl}/accounts/${accountId}`);
  }

  createAccount(data: AccountForm): Observable<Account> {
    return this.http.post<Account>(`${this.apiUrl}/accounts/`, data);
  }

  updateAccount(accountId: number, data: Partial<AccountForm>): Observable<Account> {
    return this.http.put<Account>(`${this.apiUrl}/accounts/${accountId}`, data);
  }

  updateAccountStatus(accountId: number, data: AccountStatusUpdate): Observable<Account> {
    return this.http.patch<Account>(`${this.apiUrl}/accounts/${accountId}/status`, data);
  }


  //Budget Limit

  getBudgets(): Observable<BudgetListResponse> {
  return this.http.get<BudgetListResponse>(`${this.apiUrl}/budgets/`);
}

getBudget(budgetId: number): Observable<Budget> {
  return this.http.get<Budget>(`${this.apiUrl}/budgets/${budgetId}`);
}

createBudget(data: BudgetForm): Observable<Budget> {
  return this.http.post<Budget>(`${this.apiUrl}/budgets/`, data);
}

updateBudget(budgetId: number, data: Partial<BudgetForm>): Observable<Budget> {
  return this.http.put<Budget>(`${this.apiUrl}/budgets/${budgetId}`, data);
}

updateBudgetStatus(budgetId: number, data: BudgetStatusUpdate): Observable<Budget> {
  return this.http.patch<Budget>(`${this.apiUrl}/budgets/${budgetId}/status`, data);
}
}

