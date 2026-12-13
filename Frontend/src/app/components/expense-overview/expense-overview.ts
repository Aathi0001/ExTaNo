
import { Component, EventEmitter, OnInit, Output, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ExpenseService } from '../../services/expense.service';
import { ExpenseOverview } from '../../models/expense-overview-ex.model';
import { HttpClient, HttpClientModule } from '@angular/common/http';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';

  type IconNode = [string, Record<string, string | number>];

@Component({
  selector: 'app-expense-overview',
  standalone: true,
  imports: [CommonModule, FormsModule, HttpClientModule],
  templateUrl: './expense-overview.html',
  styleUrl: './expense-overview.scss'
})
export class ExpenseOverviewComponent implements OnInit {
  @Output() navigate = new EventEmitter<'transactions' | 'recurring'>();


  
  overview: ExpenseOverview | null = null;
  iconNodes: Record<string, IconNode[]> = {};
iconCache: Record<string, SafeHtml> = {};

  loading = false;
  errorMessage = '';

  currentDate = new Date();
  selectedMonth = this.currentDate.getMonth() + 1;
  selectedYear = this.currentDate.getFullYear();

  months = [
    { value: 1, name: 'January' }, { value: 2, name: 'February' },
    { value: 3, name: 'March' }, { value: 4, name: 'April' },
    { value: 5, name: 'May' }, { value: 6, name: 'June' },
    { value: 7, name: 'July' }, { value: 8, name: 'August' },
    { value: 9, name: 'September' }, { value: 10, name: 'October' },
    { value: 11, name: 'November' }, { value: 12, name: 'December' }
  ];

  years = Array.from({ length: 6 }, (_, index) => this.currentDate.getFullYear() - index);

  constructor(private expenseService: ExpenseService, private http: HttpClient, private sanitizer: DomSanitizer, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadOverview();
    this.loadIconData();
  }

  loadIconData(): void { this.http.get<Record<string, IconNode[]>>('assets/icon-nodes.json').subscribe({ next: data => { this.iconNodes = data; this.iconCache = {}; this.cdr.detectChanges(); }, error: error => console.error('Unable to load icon definitions:', error) }); }

  getIconSvg(iconName: string | null): SafeHtml { 
    const name = iconName || 'tag'; 
    if (this.iconCache[name]) 
      return this.iconCache[name]; 
    const nodes = this.iconNodes[name]; 
    if (!nodes) 
      return this.sanitizer.bypassSecurityTrustHtml(''); 
    const allowedTags = ['path', 'circle', 'line', 'polyline', 'polygon', 'rect', 'ellipse']; 
    const allowedAttributes = ['d', 'cx', 'cy', 'r', 'x', 'y', 'x1', 'y1', 'x2', 'y2', 'points', 'width', 'height', 'rx', 'ry', 'transform', 'fill', 'stroke', 'strokeWidth', 'strokeLinecap', 'strokeLinejoin', 'opacity', 'fillRule', 'clipRule']; 
    const elements = nodes.map(([tag, attributes]) => { 
      if (!allowedTags.includes(tag)) 
        return ''; 
      const attrs = Object.entries(attributes).filter(([key]) => allowedAttributes.includes(key)).map(([key, value]) => `${key.replace(/[A-Z]/g, letter => '-' + letter.toLowerCase())}="${String(value).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')}"`).join(' '); 
      return `<${tag} ${attrs}></${tag}>`; }).join(''); 
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${elements}</svg>`; this.iconCache[name] = this.sanitizer.bypassSecurityTrustHtml(svg); return this.iconCache[name]; }


  get availableMonths() {
    return this.selectedYear === this.currentDate.getFullYear()
      ? this.months.filter(month => month.value <= this.currentDate.getMonth() + 1)
      : this.months;
  }

  loadOverview(): void {
    if (this.selectedYear > this.currentDate.getFullYear() || (this.selectedYear === this.currentDate.getFullYear() && this.selectedMonth > this.currentDate.getMonth() + 1)) return;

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
    this.loadOverview();
  }

  onYearChange(): void {
    if (this.selectedYear === this.currentDate.getFullYear() && this.selectedMonth > this.currentDate.getMonth() + 1) {
      this.selectedMonth = this.currentDate.getMonth() + 1;
    }
    this.loadOverview();
  }

  openTransactions(): void {
    this.navigate.emit('transactions');
  }

  openRecurring(): void {
    this.navigate.emit('recurring');
  }

  getMonthName(month: number): string {
    return this.months.find(item => item.value === month)?.name ?? '';
  }
}
