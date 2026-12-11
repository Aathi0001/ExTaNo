
import { Component, inject } from '@angular/core';
import { Router } from '@angular/router';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss'
})
export class Dashboard {
  private router = inject(Router);

  openExpense(): void {
    this.router.navigate(['/expense']);
  }

  openTasks(): void {
    this.router.navigate(['/task']);
  }

  openNotes(): void {
    this.router.navigate(['/notes']);
  }
}

