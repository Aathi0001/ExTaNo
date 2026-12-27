import { Component, EventEmitter, HostListener, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-form-shell',
  standalone: true,
  imports: [CommonModule],
  template: `
    @if (open || mode === 'page') {
      <div
        class="form-wrapper"
        [class.is-auto]="mode === 'auto'"
        [class.is-modal]="mode === 'modal'"
        [class.is-page]="mode === 'page'"
        (click)="mode !== 'page' && !saving && closed.emit()"
      >
        <div class="form-sheet" (click)="$event.stopPropagation()">
          <div class="form-header">
            <div>
              <h2>{{ title }}</h2>
              @if (subtitle) { <p class="form-subtitle">{{ subtitle }}</p> }
            </div>
            <button type="button" class="close-btn" aria-label="Close" [disabled]="saving" (click)="closed.emit()">&times;</button>
          </div>

          <form class="form-body" (ngSubmit)="saved.emit()">
            <div class="form-fields">
              <ng-content></ng-content>
            </div>

            @if (error) { <p class="form-error">{{ error }}</p> }

            <div class="form-actions">
              <button type="button" class="cancel-btn" [disabled]="saving" (click)="closed.emit()">Cancel</button>
              <button type="submit" class="save-btn" [disabled]="saving || saveDisabled">{{ saving ? 'Saving...' : saveLabel }}</button>
            </div>
          </form>
        </div>
      </div>
    }
  `,
  styles: [`
    @use 'variable' as *;

    /* Explicit modal (bottom sheet on mobile, centered on desktop) */
    .form-wrapper.is-modal {
      position: fixed;
      inset: 0;
      z-index: $z-index-modal;
      display: flex;
      align-items: flex-end;
      justify-content: center;
      background: rgba($bg-canvas, 0.72);
      backdrop-filter: blur(4px);

      .form-sheet {
        max-width: 520px;
        max-height: 90dvh;
        border: $border-width-thin solid $border;
        border-radius: $radius-xl $radius-xl 0 0;
      }
    }

    /* Mobile default for 'auto': fit inside .manage-detail-card, fixed header & footer */
    .form-wrapper.is-auto {
      position: absolute;
      inset: 0;
      z-index: $z-index-overlay;
      display: flex;
      flex-direction: column;
      align-items: stretch;
      justify-content: center;
      background: $bg-primary;
      border-radius: $radius-2xl;
      overflow: hidden;

      .form-sheet {
        flex: 1;
        height: 100%;
        min-height: 0;
        border: none;
        border-radius: 0;
      }
    }

    .form-wrapper.is-page {
      min-height: 100dvh;
      background: $bg-primary;

      .form-sheet {
        min-height: 100dvh;
        border: none;
        border-radius: 0;
      }
    }

    .form-sheet {
      width: 100%;
      display: flex;
      flex-direction: column;
      background: $bg-primary;
      overflow: hidden;
    }

    .form-header {
      flex-shrink: 0;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: $spacing-4 $spacing-5;
      border-bottom: $border-width-thin solid $border;

      h2 { margin: 0; }
    }

    .form-subtitle {
      margin: $spacing-1 0 0;
      color: $text-secondary;
      font-size: $font-size-sm;
    }

    .close-btn {
      width: 40px;
      height: 40px;
      min-height: unset;
      padding: 0;
      border: none;
      border-radius: $radius-full;
      background: $bg-card;
      color: $text-primary;
      font-size: 1.5rem;
      line-height: 1;
      display: grid;
      place-items: center;
    }

    .form-body {
      display: flex;
      flex-direction: column;
      flex: 1;
      min-height: 0;
      overflow: hidden;
    }

    .form-fields {
      flex: 1;
      min-height: 0;
      padding: $spacing-4 $spacing-5;
      overflow-y: auto;
    }

    .form-error {
      flex-shrink: 0;
      margin: 0;
      padding: 0 $spacing-5 $spacing-2;
      color: $danger;
      font-size: $font-size-sm;
    }

    .form-actions {
      flex-shrink: 0;
      display: flex;
      gap: $spacing-3;
      padding: $spacing-4 $spacing-5;
      border-top: $border-width-thin solid $border;
      background: $bg-primary;

      button { flex: 1; }
    }

    .cancel-btn {
      background: $bg-card;
      color: $text-primary;
    }

    /* Desktop: both 'auto' and 'modal' become a normal centered modal */
    @media (min-width: $breakpoint-md) {
      .form-wrapper.is-auto,
      .form-wrapper.is-modal {
        position: fixed;
        inset: 0;
        z-index: $z-index-modal;
        align-items: center;
        justify-content: center;
        padding: $spacing-4;
        background: rgba($bg-canvas, 0.72);
        backdrop-filter: blur(4px);
        border-radius: 0;

        .form-sheet {
          flex: none;
          width: 100%;
          max-width: 520px;
          height: auto;
          min-height: unset;
          max-height: 90dvh;
          border: $border-width-thin solid $border;
          border-radius: $radius-xl;
          box-shadow: $shadow-lg;
        }
      }
    }
  `],
})
export class FormShell {
  @Input() open = false;
  @Input() mode: 'auto' | 'modal' | 'page' = 'auto';
  @Input() title = '';
  @Input() subtitle = '';
  @Input() saveLabel = 'Save';
  @Input() saving = false;
  @Input() saveDisabled = false;
  @Input() error = '';

  @Output() closed = new EventEmitter<void>();
  @Output() saved = new EventEmitter<void>();

  @HostListener('document:keydown.escape')
  onEscape(): void {
    if (this.open && !this.saving && this.mode !== 'page') {
      this.closed.emit();
    }
  }
}