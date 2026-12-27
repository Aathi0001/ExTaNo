export type TransactionType = 'income' | 'expense' | 'transfer';

export interface TransactionSummary {
  month: number;
  year: number;
  total_received: number;
  total_spent: number;
  net_balance: number;
}

export interface TransactionItem {
  id: number;
  title: string;
  transaction_type: TransactionType;
  to_account_id?: number | null;
  to_account_name?: string | null;
  amount: number;
  category_name: string | null;
  category_icon: string | null;
  category_color: string | null;
  account_name: string;
  payment_method_name: string | null;
  transaction_date: string;
  description: string | null;
  reference_number: string | null;
  status: string;
}

export interface TransactionListResponse {
  month: number;
  year: number;
  items: TransactionItem[];
  has_more: boolean;
  next_skip: number | null;
}


export interface TransactionCreate {
  title: string;
  transaction_type: TransactionType;
  to_account_id?: number | null;
  amount: number;
  category_id: number | null;
  account_id: number;
  payment_method_id: number | null;
  tag_ids: number[];
  transaction_date: string;
  description: string | null;
  reference_number: string | null;
  status: 'completed' | 'pending' | 'cancelled';
}

export interface TransactionUpdate {
  title?: string;
  transaction_type?: TransactionType;
  account_id?: number;
  to_account_id?: number | null;
  amount?: number;
  category_id?: number | null;
  payment_method_id?: number | null;
  tag_ids?: number[];
  transaction_date?: string;
  description?: string | null;
  reference_number?: string | null;
  status?: 'completed' | 'pending' | 'cancelled';
}
