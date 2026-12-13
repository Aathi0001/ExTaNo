
export interface BudgetCategory {
  id: number;
  category_id: number;
  category_name: string;
  icon: string | null;
  color: string | null;
  allocated_amount: number;
}

export interface Budget {
  id: number;
  name: string;
  amount: number;
  period_type: string;
  start_date: string;
  end_date: string;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  categories: BudgetCategory[];
}

export interface BudgetCategoryForm {
  category_id: number;
  allocated_amount: number;
}

export interface BudgetForm {
  name: string;
  amount: number;
  period_type: string;
  start_date: string;
  end_date: string;
  description: string | null;
  categories: BudgetCategoryForm[];
}

export interface BudgetStatusUpdate {
  is_active: boolean;
}

export interface BudgetListResponse {
  total_count: number;
  budgets: Budget[];
}

