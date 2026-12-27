
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';


import { Account, AccountForm, AccountStatusUpdate, AccountListResponse } from '../models/account-ex.model';

import { Budget, BudgetForm, BudgetStatusUpdate, BudgetListResponse } from '../models/budget-limit-ex.model';

import { Category, CategoryCreate, CategoryUpdate, CategoryStatusUpdate, ColorPalette } from '../models/category-ex.model';


import { PaymentMethod, PaymentMethodForm, PaymentMethodStatusUpdate } from '../models/payment-method-ex.model';
import { RecurringTransaction, RecurringTransactionForm, RecurringTransactionStatusUpdate } from '../models/recurring-transaction-ex.model';
import { ExpenseTag, ExpenseTagForm } from '../models/tag-ex.model';

import { ExpenseOverview } from '../models/expense-overview-ex.model';

import { TransactionSummary, TransactionItem, TransactionListResponse, TransactionCreate, TransactionUpdate } from '../models/transaction-ex.model';


@Injectable({
  providedIn: 'root'
})
export class ExpenseService {
  private readonly apiUrl = `${environment.apiUrl}/expenses`;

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

// Categories

getCategories(): Observable<Category[]> {
  return this.http.get<Category[]>(`${this.apiUrl}/categories/`);
}

getCategory(categoryId: number): Observable<Category> {
  return this.http.get<Category>(`${this.apiUrl}/categories/${categoryId}`);
}

getCategoryColors(): Observable<ColorPalette[]> {
  return this.http.get<ColorPalette[]>(`${this.apiUrl}/categories/colors`);
}

createCategory(data: CategoryCreate): Observable<Category> {
  return this.http.post<Category>(`${this.apiUrl}/categories/`, data);
}

updateCategory(categoryId: number, data: Partial<CategoryUpdate>): Observable<Category> {
  return this.http.put<Category>(`${this.apiUrl}/categories/${categoryId}`, data);
}

updateCategoryStatus(categoryId: number, data: CategoryStatusUpdate): Observable<Category> {
  return this.http.patch<Category>(`${this.apiUrl}/categories/${categoryId}/status`, data);
}


  // Payment Methods

  getPaymentMethods(): Observable<PaymentMethod[]> {
    return this.http.get<PaymentMethod[]>(`${this.apiUrl}/payment-methods/`);
  }

  getPaymentMethod(paymentMethodId: number): Observable<PaymentMethod> {
    return this.http.get<PaymentMethod>(`${this.apiUrl}/payment-methods/${paymentMethodId}`);
  }

  createPaymentMethod(data: PaymentMethodForm): Observable<PaymentMethod> {
    return this.http.post<PaymentMethod>(`${this.apiUrl}/payment-methods/`, data);
  }

  updatePaymentMethod(paymentMethodId: number, data: Partial<PaymentMethodForm>): Observable<PaymentMethod> {
    return this.http.put<PaymentMethod>(`${this.apiUrl}/payment-methods/${paymentMethodId}`, data);
  }

  updatePaymentMethodStatus(paymentMethodId: number, data: PaymentMethodStatusUpdate): Observable<PaymentMethod> {
    return this.http.patch<PaymentMethod>(`${this.apiUrl}/payment-methods/${paymentMethodId}/status`, data);
  }


  // Recurring Transactions

  getRecurringTransactions(): Observable<RecurringTransaction[]> {
    return this.http.get<RecurringTransaction[]>(`${this.apiUrl}/recurring-transactions/`);
  }

  getRecurringTransaction(recurringTransactionId: number): Observable<RecurringTransaction> {
    return this.http.get<RecurringTransaction>(`${this.apiUrl}/recurring-transactions/${recurringTransactionId}`);
  }

  createRecurringTransaction(data: RecurringTransactionForm): Observable<RecurringTransaction> {
    return this.http.post<RecurringTransaction>(`${this.apiUrl}/recurring-transactions/`, data);
  }

  updateRecurringTransaction(recurringTransactionId: number, data: Partial<RecurringTransactionForm>): Observable<RecurringTransaction> {
    return this.http.put<RecurringTransaction>(`${this.apiUrl}/recurring-transactions/${recurringTransactionId}`, data);
  }

  updateRecurringTransactionStatus(recurringTransactionId: number, data: RecurringTransactionStatusUpdate): Observable<RecurringTransaction> {
    return this.http.patch<RecurringTransaction>(`${this.apiUrl}/recurring-transactions/${recurringTransactionId}/status`, data);
  }



  // Expense Tags

  getExpenseTags(): Observable<ExpenseTag[]> {
    return this.http.get<ExpenseTag[]>(`${this.apiUrl}/tags/`);
  }

  getExpenseTag(tagId: number): Observable<ExpenseTag> {
    return this.http.get<ExpenseTag>(`${this.apiUrl}/tags/${tagId}`);
  }

  createExpenseTag(data: ExpenseTagForm): Observable<ExpenseTag> {
    return this.http.post<ExpenseTag>(`${this.apiUrl}/tags/`, data);
  }

  updateExpenseTag(tagId: number, data: Partial<ExpenseTagForm>): Observable<ExpenseTag> {
    return this.http.put<ExpenseTag>(`${this.apiUrl}/tags/${tagId}`, data);
  }

  deleteExpenseTag(tagId: number): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/tags/${tagId}`);
  }



  getExpenseOverview(month: number, year: number): Observable<ExpenseOverview> { 
    return this.http.get<ExpenseOverview>(`${this.apiUrl}/overview/?month=${month}&year=${year}`); 
  }

  
getTransactionSummary(month: number, year: number): Observable<TransactionSummary> { return this.http.get<TransactionSummary>(`${this.apiUrl}/transactions/summary/?month=${month}&year=${year}`); }

getTransactions(month: number, year: number, skip: number = 0, limit: number = 20): Observable<TransactionListResponse> { return this.http.get<TransactionListResponse>(`${this.apiUrl}/transactions/?month=${month}&year=${year}&skip=${skip}&limit=${limit}`); }


// Transactions

getTransaction(transactionId: number): Observable<TransactionItem> {
  return this.http.get<TransactionItem>(`${this.apiUrl}/transactions/${transactionId}/`);
}

createTransaction(data: TransactionCreate): Observable<TransactionItem> {
  return this.http.post<TransactionItem>(`${this.apiUrl}/transactions/`, data);
}

updateTransaction(transactionId: number, data: TransactionUpdate): Observable<TransactionItem> {
  return this.http.put<TransactionItem>(`${this.apiUrl}/transactions/${transactionId}/`, data);
}

deleteTransaction(transactionId: number, isTransfer = false): Observable<{ message: string }> {
  return this.http.delete<{ message: string }>(
    `${this.apiUrl}/expenses/transactions/${transactionId}/?is_transfer=${isTransfer}`
  );
}
}

