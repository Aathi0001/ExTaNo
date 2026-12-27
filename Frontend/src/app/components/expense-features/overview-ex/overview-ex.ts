import { Component, EventEmitter, Input, OnInit, Output, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { ExpenseService } from '../../../services/expense.service';
import { ExpenseOverview } from '../../../models/expense-overview-ex.model';
import { AppIconsComponent, AppIconsService } from '../../shared/app-icons';
import { matchesSearch } from '../../shared/search.util';

@Component({
  selector: 'app-overview-ex',
  standalone: true,
  imports: [CommonModule, FormsModule, AppIconsComponent],
  templateUrl: './overview-ex.html',
  styleUrl: './overview-ex.scss'
})
export class OverviewEx implements OnInit {
  @Input() searchQuery = '';
  @Output() navigate = new EventEmitter<{ target: 'transactions' | 'recurring'; month: number; year: number }>();

  overview: ExpenseOverview | null = null;
  loading = false;
  errorMessage = '';

  currentDate = new Date();
  selectedMonth = this.currentDate.getMonth() + 1;
  selectedYear = this.currentDate.getFullYear();

  showDatePicker = false;

  months = [
    { value: 1, name: 'January' }, { value: 2, name: 'February' },
    { value: 3, name: 'March' }, { value: 4, name: 'April' },
    { value: 5, name: 'May' }, { value: 6, name: 'June' },
    { value: 7, name: 'July' }, { value: 8, name: 'August' },
    { value: 9, name: 'September' }, { value: 10, name: 'October' },
    { value: 11, name: 'November' }, { value: 12, name: 'December' }
  ];

  years = Array.from({ length: 6 }, (_, index) => this.currentDate.getFullYear() - index);

  constructor(
    private expenseService: ExpenseService,
    private iconService: AppIconsService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadOverview();
    this.iconService.loadIcons().subscribe(() => this.cdr.detectChanges());
  }

  get shortDateLabel(): string {
    return `${this.getMonthName(this.selectedMonth).slice(0, 3)} ${this.selectedYear}`;
  }

  get availableMonths() {
    return this.selectedYear === this.currentDate.getFullYear()
      ? this.months.filter(month => month.value <= this.currentDate.getMonth() + 1)
      : this.months;
  }

  get filteredRecentTransactions() {
    if (!this.overview) return [];
    return this.overview.recent_transactions.filter(tx =>
      matchesSearch(this.searchQuery, tx.title, tx.category_name, tx.account_name, tx.status)
    );
  }

  get filteredRecurringTransactions() {
    if (!this.overview) return [];
    return this.overview.recurring_transactions.filter(rec =>
      matchesSearch(this.searchQuery, rec.title, rec.category_name, rec.account_name, rec.frequency)
    );
  }

  get spentPercent(): number {
    if (!this.overview) return 0;
    const total = Number(this.overview.total_income || 0);
    const spent = Number(this.overview.total_spent || 0);
    if (total <= 0) return spent > 0 ? 100 : 0;
    return Math.min(100, Math.round((spent / total) * 100));
  }

  get savingsRingPercent(): number {
    if (!this.overview) return 0;
    return Math.max(0, Math.min(100, Math.round(Number(this.overview.savings_rate || 0))));
  }

  get cashFlowDonut(): string {
    const pct = this.spentPercent;
    if (!this.overview || (this.overview.total_income <= 0 && this.overview.total_spent <= 0)) {
      return `conic-gradient(#383838 0% 100%)`;
    }
    return `conic-gradient(#E3C2EB 0% ${pct}%, #E6F463 ${pct}% 100%)`;
  }

  loadOverview(): void {
    if (
      this.selectedYear > this.currentDate.getFullYear() ||
      (this.selectedYear === this.currentDate.getFullYear() && this.selectedMonth > this.currentDate.getMonth() + 1)
    ) {
      return;
    }

    this.loading = true;
    this.errorMessage = '';

    this.expenseService.getExpenseOverview(this.selectedMonth, this.selectedYear).subscribe({
      next: (data) => {
        this.overview = data;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.overview = null;
        this.errorMessage = 'Unable to load expense overview.';
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  onMonthChange(): void {
    this.showDatePicker = false;
    this.loadOverview();
  }

  onYearChange(): void {
    if (this.selectedYear === this.currentDate.getFullYear() && this.selectedMonth > this.currentDate.getMonth() + 1) {
      this.selectedMonth = this.currentDate.getMonth() + 1;
    }
    this.loadOverview();
  }

  openTransactions(): void {
    this.navigate.emit({
      target: 'transactions',
      month: this.selectedMonth,
      year: this.selectedYear
    });
  }

  openRecurring(): void {
    this.navigate.emit({
      target: 'recurring',
      month: this.selectedMonth,
      year: this.selectedYear
    });
  }

  getMonthName(month: number): string {
    return this.months.find(item => item.value === month)?.name ?? '';
  }
}