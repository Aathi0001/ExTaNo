
export interface ExpenseTag {
  id: number;
  name: string;
  color: string | null;
  created_at: string;
}

export interface ExpenseTagForm {
  name: string;
  color: string | null;
}
