import { AbstractControl, FormControl, FormGroup, Validators } from '@angular/forms';

export type TransactionType = 'income' | 'expense' | 'transfer';
export type TransactionStatus = 'completed' | 'pending' | 'cancelled';

/** Returns current local date/time formatted for <input type="datetime-local"> */
export function getCurrentLocalDate(): string {
  const now = new Date();
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 16);
}

/** Converts Angular control errors into a clean message for the UI */
export function getFieldError(control: AbstractControl | null, label: string): string {
  if (!control || !control.errors || !(control.touched || control.dirty)) {
    return '';
  }

  const errors = control.errors;
  if (errors['required']) return `${label} is required.`;
  if (errors['minlength']) return `${label} must be at least ${errors['minlength'].requiredLength} characters.`;
  if (errors['maxlength']) return `${label} cannot exceed ${errors['maxlength'].requiredLength} characters.`;
  if (errors['min']) return `${label} must be at least ${errors['min'].min}.`;
  if (errors['max']) return `${label} cannot exceed ${errors['max'].max}.`;

  return `Invalid ${label.toLowerCase()}.`;
}

// ==========================================
// Central Form Builders (Add new forms here)
// ==========================================

export function createTransactionForm() {
  return new FormGroup({
    title: new FormControl('', { nonNullable: true, validators: [Validators.required, Validators.maxLength(200)] }),
    amount: new FormControl(0, { nonNullable: true, validators: [Validators.required, Validators.min(0.01)] }),
    transaction_type: new FormControl<TransactionType | null>('expense'),
    account_id: new FormControl<number | null>(null, { validators: [Validators.required, Validators.min(1)] }),
    to_account_id: new FormControl<number | null>(null, { validators: [Validators.min(1)] }),
    category_id: new FormControl<number | null>(null, { validators: [Validators.min(1)] }),
    payment_method_id: new FormControl<number | null>(null, { validators: [Validators.min(1)] }),
    tag_ids: new FormControl<number[] | null>([]),
    transaction_date: new FormControl<string | null>(getCurrentLocalDate()),
    status: new FormControl<TransactionStatus | null>('completed'),
    description: new FormControl<string | null>(null, { validators: [Validators.maxLength(500)] }),
    reference_number: new FormControl<string | null>(null, { validators: [Validators.maxLength(100)] }),
  });
}

export function createAccountForm() {
  return new FormGroup({
    name: new FormControl('', { nonNullable: true, validators: [Validators.required, Validators.maxLength(100)] }),
    account_type: new FormControl('cash', { nonNullable: true, validators: [Validators.required, Validators.maxLength(30)] }),
    initial_amount: new FormControl(0, { nonNullable: true, validators: [Validators.required, Validators.min(0)] }),
    currency: new FormControl('INR', { nonNullable: true, validators: [Validators.required, Validators.minLength(3), Validators.maxLength(3)] }),
    description: new FormControl<string | null>(null, { validators: [Validators.maxLength(500)] }),
  });
}

export function createCategoryForm() {
  return new FormGroup({
    name: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.maxLength(100)]
    }),
    category_type: new FormControl<'expense' | 'income'>('expense', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    icon: new FormControl('tag', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    color: new FormControl('#64748B', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    parent_id: new FormControl<number | null>(null),
    description: new FormControl<string | null>(null, {
      validators: [Validators.maxLength(500)]
    })
  });
}

export function createBudgetForm() {
  return new FormGroup({
    name: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.maxLength(100)]
    }),
    amount: new FormControl(0, {
      nonNullable: true,
      validators: [Validators.required, Validators.min(0.01)]
    }),
    period_type: new FormControl<'weekly' | 'monthly' | 'yearly' | 'custom'>('monthly', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    start_date: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    end_date: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    description: new FormControl<string | null>(null, {
      validators: [Validators.maxLength(500)]
    })
  });
}

export function createPaymentMethodForm() {
  return new FormGroup({
    name: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.maxLength(100)]
    }),
    method_type: new FormControl('cash', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    account_id: new FormControl<number | null>(null),
    description: new FormControl<string | null>(null, {
      validators: [Validators.maxLength(500)]
    })
  });
}

export function createRecurringTransactionForm() {
  return new FormGroup({
    title: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.maxLength(100)]
    }),
    transaction_type: new FormControl<'expense' | 'income'>('expense', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    amount: new FormControl(0, {
      nonNullable: true,
      validators: [Validators.required, Validators.min(0.01)]
    }),
    category_id: new FormControl<number | null>(null),
    account_id: new FormControl(0, {
      nonNullable: true,
      validators: [Validators.required, Validators.min(1)]
    }),
    payment_method_id: new FormControl<number | null>(null),
    frequency: new FormControl<'daily' | 'weekly' | 'monthly' | 'yearly'>('monthly', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    start_date: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    next_due_date: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required]
    }),
    end_date: new FormControl<string | null>(null),
    description: new FormControl<string | null>(null, {
      validators: [Validators.maxLength(500)]
    })
  });
}

export function createTagForm() {
  return new FormGroup({
    name: new FormControl('', {
      nonNullable: true,
      validators: [Validators.required, Validators.maxLength(50)]
    }),
    color: new FormControl('#E6F463', {
      nonNullable: true,
      validators: [Validators.required]
    })
  });
}