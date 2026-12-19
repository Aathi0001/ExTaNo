
import { Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { CreateFab } from '../shared/create-fab';
import { ActionButton } from '../shared/action-button';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CreateFab, ActionButton],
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

