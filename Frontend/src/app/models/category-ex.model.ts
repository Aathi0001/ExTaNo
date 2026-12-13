
export interface Category {
  id: number;
  name: string;
  category_type: 'expense' | 'income';
  icon: string;
  color: string;
  parent_id: number | null;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string | null;
}

export interface CategoryCreate {
  name: string;
  category_type: 'expense' | 'income';
  icon: string;
  color: string;
  parent_id?: number | null;
  description?: string | null;
}

export interface CategoryUpdate {
  name?: string;
  icon?: string;
  color?: string;
  parent_id?: number | null;
  description?: string | null;
}

export interface CategoryStatusUpdate {
  is_active: boolean;
}

export interface ColorPalette {
  id: number;
  name: string;
  hex_code: string;
  color_type: string;
  position: number;
}
