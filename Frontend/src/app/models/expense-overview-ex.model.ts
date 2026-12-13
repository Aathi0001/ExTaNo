
export interface OverviewTransaction {
  id: number;
  title: string;
  transaction_type: 'income' | 'expense';
  amount: number;
  category_name: string | null;
  category_icon: string | null;
  category_color: string | null;
  account_name: string;
  payment_method_name: string | null;
  transaction_date: string;
  status: string;
}

export interface OverviewRecurringTransaction {
  id: number;
  title: string;
  transaction_type: 'income' | 'expense';
  amount: number;
  category_name: string | null;
  category_icon: string | null;
  category_color: string | null;
  account_name: string;
  payment_method_name: string | null;
  frequency: string;
  next_due_date: string;
}

export interface ExpenseOverview {
  month: number;
  year: number;
  total_income: number;
  total_spent: number;
  net_savings: number;
  savings_rate: number;
  recent_transactions: OverviewTransaction[];
  recurring_transactions: OverviewRecurringTransaction[];
}
