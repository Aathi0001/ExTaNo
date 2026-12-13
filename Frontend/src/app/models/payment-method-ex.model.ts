
export interface PaymentMethod {
  id: number;
  name: string;
  method_type: string;
  account_id: number | null;
  account_name: string | null;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface PaymentMethodForm {
  name: string;
  method_type: string;
  account_id: number | null;
  description: string | null;
}

export interface PaymentMethodStatusUpdate {
  is_active: boolean;
}
