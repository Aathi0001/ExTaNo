
export interface RecurringTransaction {
  id: number;
  title: string;
  transaction_type: string;
  amount: number;
  category_id: number | null;
  category_name: string | null;
  category_icon: string | null;
  category_color: string | null;
  account_id: number;
  account_name: string;
  payment_method_id: number | null;
  payment_method_name: string | null;
  frequency: string;
  start_date: string;
  end_date: string | null;
  next_due_date: string;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface RecurringTransactionForm {
  title: string;
  transaction_type: string;
  amount: number;
  category_id: number | null;
  account_id: number;
  payment_method_id: number | null;
  frequency: string;
  start_date: string;
  end_date: string | null;
  next_due_date: string;
  description: string | null;
}

export interface RecurringTransactionStatusUpdate {
  is_active: boolean;
}
