
import { Component, DestroyRef, inject, ChangeDetectorRef } from '@angular/core';
import { AbstractControl, FormBuilder, ReactiveFormsModule, ValidationErrors, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { TimeoutError, timeout, finalize } from 'rxjs';
import { AuthService } from '../../services/auth.service';

function passwordMatchValidator(control: AbstractControl): ValidationErrors | null {
  const password = control.get('password')?.value;
  const confirmPassword = control.get('confirmPassword')?.value;
  if (!confirmPassword) return null;
  return password === confirmPassword ? null : { passwordMismatch: true };
}

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './register.html',
  styleUrl: './register.scss'
})
export class Register {
  private fb = inject(FormBuilder);
  private authService = inject(AuthService);
  private router = inject(Router);
  private destroyRef = inject(DestroyRef);
  private usernameCheckId = 0;
  private cdr = inject(ChangeDetectorRef);

  currentStep = 1;
  checkingUsername = false;
  submitting = false;
  showPassword = false;
  showConfirmPassword = false;
  usernameAvailable: boolean | null = null;
  usernameMessage = '';
  registerMessage = '';

  registerForm = this.fb.nonNullable.group({
    full_name: ['', [Validators.required, Validators.minLength(2), Validators.maxLength(150)]],
    email: ['', [Validators.required, Validators.email, Validators.maxLength(254)]],
    username: ['', [Validators.required, Validators.minLength(3), Validators.maxLength(100)]],
    password: ['', [Validators.required, Validators.minLength(8), Validators.maxLength(128)]],
    confirmPassword: ['', Validators.required]
  }, { validators: passwordMatchValidator });

  constructor() {
    this.registerForm.controls.username.valueChanges.pipe(takeUntilDestroyed(this.destroyRef)).subscribe(() => {
      this.usernameCheckId++;
      this.usernameAvailable = null;
      this.usernameMessage = '';
      this.checkingUsername = false;
    });
  }

  nextStep(): void {
    if (this.currentStep === 1) {
      const { full_name, email } = this.registerForm.controls;
      full_name.markAsTouched();
      email.markAsTouched();
      if (full_name.invalid || email.invalid) return;
    }

    if (this.currentStep === 2) {
      const username = this.registerForm.controls.username;
      username.markAsTouched();
      if (username.invalid) {
        this.usernameMessage = 'Enter a valid username (3–100 characters).';
        return;
      }
      if (this.usernameAvailable !== true) {
        this.usernameMessage = 'Please check username availability first.';
        return;
      }
    }

    if (this.currentStep < 3) {
      this.registerMessage = '';
      this.currentStep++;
    }
  }

  previousStep(): void {
    if (this.currentStep > 1) {
      this.registerMessage = '';
      this.currentStep--;
    }
  }

  checkUsername(): void {
    const usernameControl = this.registerForm.controls.username;
    usernameControl.markAsTouched();

    if (this.checkingUsername) return;

    if (usernameControl.invalid) {
      this.usernameAvailable = null;
      this.usernameMessage = 'Enter a valid username (3–100 characters).';
      return;
    }

    const requestedUsername = usernameControl.value;
    const requestId = ++this.usernameCheckId;

    this.checkingUsername = true;
    this.usernameAvailable = null;
    this.usernameMessage = '';

    this.authService.checkUsername({ username: requestedUsername }).pipe(
      timeout({ first: 10000 }),
      finalize(() => {
        if (requestId === this.usernameCheckId) this.checkingUsername = false;
      })
    ).subscribe({
      next: (response) => {
        if (requestId !== this.usernameCheckId) return;
        this.usernameAvailable = response.available;
        this.usernameMessage = response.available ? 'Username is available.' : 'Username is already taken.';
	this.cdr.markForCheck();
      },
      error: (error) => {
        if (requestId !== this.usernameCheckId) return;
        this.usernameAvailable = null;
        this.usernameMessage = error instanceof TimeoutError
          ? 'The server is taking too long to respond. Please try again.'
          : error.status === 0
            ? 'Unable to connect to the server. Please check your connection and try again.'
            : error.error?.detail || 'Unable to check username. Please try again.';
	this.cdr.markForCheck();
      }
    });
  }

  onRegister(): void {
    this.registerForm.markAllAsTouched();

    if (this.registerForm.invalid) {
      if (this.registerForm.controls.full_name.invalid || this.registerForm.controls.email.invalid) {
        this.currentStep = 1;
      } else if (this.registerForm.controls.username.invalid) {
        this.currentStep = 2;
      } else {
        this.currentStep = 3;
      }
      this.registerMessage = 'Please correct the form errors.';
      return;
    }

    if (this.usernameAvailable !== true) {
      this.currentStep = 2;
      this.registerMessage = 'Please check username availability first.';
      return;
    }

    if (this.submitting) return;

    this.submitting = true;
    this.registerMessage = '';

    const { full_name, username, email, password } = this.registerForm.getRawValue();

    this.authService.register({ full_name, username, email, password }).pipe(
      timeout({ first: 15000 }),
      finalize(() => this.submitting = false)
    ).subscribe({
      next: (response) => {
        this.registerMessage = response.message || 'Account created successfully.';
        this.router.navigate(['/login']);
      },
      error: (error) => {
        if (error instanceof TimeoutError) {
          this.registerMessage = 'The server is taking too long to respond. Please try again.';
        } else if (error.status === 0) {
          this.registerMessage = 'Unable to connect to the server. Please check your connection and try again.';
        } else if (error.status === 409) {
          this.usernameAvailable = false;
          this.usernameMessage = error.error?.detail || 'Username is already taken. Please choose another.';
          this.currentStep = 2;
        } else {
          this.registerMessage = error.error?.detail || 'Registration failed. Please try again later.';
        }
      }
    });
  }
}

