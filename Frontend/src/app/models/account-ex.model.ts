
export interface Account {
  id: number;
  name: string;
  account_type: string;
  initial_amount: number;
  currency: string;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  deactivated_at: string | null;
}

export interface AccountForm {
  name: string;
  account_type: string;
  initial_amount: number;
  currency: string;
  description: string | null;
}

export interface AccountStatusUpdate {
  is_active: boolean;
}

export interface AccountListResponse {
  active_count: number;
  inactive_count: number;
  accounts: Account[];
}

