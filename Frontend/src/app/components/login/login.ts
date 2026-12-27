
import { Component, inject, ChangeDetectorRef } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { finalize } from 'rxjs';
import { AuthService } from '../../services/auth.service';
import { SessionService } from '../../services/session.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './login.html',
  styleUrl: './login.scss'
})
export class Login {
  private fb = inject(FormBuilder);
  private authService = inject(AuthService);
  private sessionService = inject(SessionService);
  private router = inject(Router);
  private cdr = inject(ChangeDetectorRef);

  loginForm = this.fb.nonNullable.group({ username: ['', Validators.required], password: ['', Validators.required], rememberMe: [true] });
  showPassword = false;
  submitting = false;
  loginMessage = '';

  onLogin(): void {
    if (this.loginForm.invalid || this.submitting) {
      this.loginForm.markAllAsTouched();
      return;
    }

    const { username, password, rememberMe } = this.loginForm.getRawValue();
    this.loginMessage = '';
    this.submitting = true;

    this.authService.login({ username, password }).pipe(
      finalize(() => this.submitting = false)
    ).subscribe({
      next: (response) => {
        this.sessionService.saveSession(response, rememberMe);
        this.router.navigate(['/dashboard']);
        this.cdr.markForCheck();
      },
      error: (error) => {
        this.loginMessage = error.status === 0
          ? 'Unable to connect to the server. Please try again.'
          : error.status === 401
            ? 'Invalid username or password.'
            : error.error?.detail || 'Login failed. Please try again.';
      }
    });
  }
}

