import { Component, EventEmitter, Input, Output } from '@angular/core';

export type ActionVariant = 'edit' | 'disable' | 'restore';

@Component({
  selector: 'app-action-button',
  standalone: true,
  template: `
    <button
      type="button"
      class="ex-action-btn"
      [class.is-edit]="variant === 'edit'"
      [class.is-disable]="variant === 'disable'"
      [class.is-restore]="variant === 'restore'"
      [class.is-icon-only]="iconOnly"
      [disabled]="disabled"
      [attr.aria-label]="displayLabel"
      [attr.title]="displayLabel"
      (click)="clicked.emit($event)"
    >
      <!-- EDIT (Minimal Pencil) -->
      @if (variant === 'edit') {
        <svg class="ex-btn-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path
            d="M16.5 4.5l3 3L8 19H5v-3L16.5 4.5z"
            stroke="currentColor"
            stroke-width="1.9"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </svg>
      }

      <!-- DISABLE / PAUSE (Minimal Slash Circle) -->
      @if (variant === 'disable') {
        <svg class="ex-btn-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <circle cx="12" cy="12" r="8.5" stroke="currentColor" stroke-width="1.9" />
          <path d="M6.5 6.5l11 11" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" />
        </svg>
      }

      <!-- RESTORE / ENABLE (Minimal Counter-Clockwise Refresh) -->
      @if (variant === 'restore') {
        <svg class="ex-btn-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path
            d="M4.5 12a7.5 7.5 0 1 1 2.2 5.3M4.5 12V7.5M4.5 12H9"
            stroke="currentColor"
            stroke-width="1.9"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </svg>
      }

      @if (!iconOnly) {
        <span class="ex-btn-text">{{ displayLabel }}</span>
      }
    </button>
  `,
  styles: [`
    @use 'variable' as *;

    .ex-action-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;

      height: 34px;                     // Sleek 34.dp height
      padding: 0 11px;
      border-radius: $radius-md;        // 8.dp
      border: 1px solid rgba(255, 255, 255, 0.08);
      background-color: rgba(255, 255, 255, 0.04);
      color: $text-tertiary;            // Calm #E0E0E0 monochrome default

      font-family: $font-primary;
      font-size: 13px;
      font-weight: $font-weight-medium;
      line-height: 1;
      white-space: nowrap;

      cursor: pointer;
      user-select: none;
      -webkit-tap-highlight-color: transparent;
      transition: background-color $transition-fast, color $transition-fast, border-color $transition-fast, transform $transition-fast;

      .ex-btn-icon {
        width: 15px;
        height: 15px;
        flex-shrink: 0;
        display: block;
      }

      /* Icon-only mode for list rows */
      &.is-icon-only {
        width: 34px;
        padding: 0;
        border-radius: $radius-full;
        border-color: transparent;
        background-color: transparent;
        color: $text-secondary;

        &:hover:not(:disabled) {
          background-color: rgba(255, 255, 255, 0.08);
        }
      }

      /* Edit: stays clean neutral */
      &.is-edit:hover:not(:disabled) {
        background-color: rgba(255, 255, 255, 0.1);
        color: $text-primary;
      }

      /* Disable: quiet until hovered/pressed, then subtle warm red */
      &.is-disable:hover:not(:disabled) {
        background-color: rgba(239, 68, 68, 0.12);
        border-color: rgba(239, 68, 68, 0.28);
        color: $danger;
      }

      /* Restore: quiet until hovered/pressed, then your brand lime accent */
      &.is-restore:hover:not(:disabled) {
        background-color: rgba(230, 244, 99, 0.12);
        border-color: rgba(230, 244, 99, 0.3);
        color: $primary;                // #E6F463 matches your brand!
      }

      &:active:not(:disabled) {
        transform: scale(0.95);
      }

      &:disabled {
        opacity: $opacity-disabled;
        cursor: not-allowed;
      }
    }
  `]
})
export class ActionButton {
  @Input({ required: true }) variant!: ActionVariant;
  @Input() label?: string;
  @Input() iconOnly = false;
  @Input() disabled = false;
  @Output() clicked = new EventEmitter<Event>();

  get displayLabel(): string {
    if (this.label) return this.label;
    switch (this.variant) {
      case 'edit': return 'Edit';
      case 'disable': return 'Disable';
      case 'restore': return 'Restore';
    }
  }
}
