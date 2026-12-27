import { ChangeDetectorRef, Component, EventEmitter, Input, OnChanges, OnDestroy, Output, SimpleChanges, signal } from '@angular/core';

@Component({
  selector: 'app-create-fab',
  standalone: true,
  template: `
    <button
      type="button"
      class="ex-fab-create"
      [class.is-no-nav]="noBottomNav"
      [class.is-expanded]="isExpanded()"
      [disabled]="disabled"
      [attr.aria-label]="label"
      (click)="clicked.emit()"
    >
      <svg class="ex-fab-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <defs>
          <mask id="ex-plus-cut">
            <rect width="24" height="24" fill="white" />
            <line
              x1="9.8"
              y1="9.8"
              x2="14.2"
              y2="14.2"
              stroke="black"
              stroke-width="1.2"
              stroke-linecap="round"
            />
          </mask>
        </defs>

        <g mask="url(#ex-plus-cut)">
          <path
            d="M12 4.5V19.5M4.5 12H19.5"
            stroke="currentColor"
            stroke-width="3.2"
            stroke-linecap="round"
          />
        </g>
      </svg>

      @if (text) {
        <span class="ex-fab-label-wrap">
          <span class="ex-fab-label">{{ text }}</span>
        </span>
      }
    </button>
  `,
  styles: [`
    @use 'variable' as *;

    .ex-fab-create {
      position: fixed;
      right: 38px;
      bottom: calc(#{$bottom-nav-height} - 30px);
      z-index: $z-index-sticky;

      display: inline-flex;
      align-items: center;
      justify-content: center;

      height: 68px;
      min-width: 68px;
      padding: 0 17px;
      border: none;
      border-radius: $radius-full;

      background-color: $primary;
      color: $text-inverse;
      box-shadow: $shadow-lg;

      cursor: pointer;
      user-select: none;
      -webkit-tap-highlight-color: transparent;
      transition:
        background-color $transition-fast,
        transform $transition-fast,
        box-shadow $transition-fast,
        padding 0.35s cubic-bezier(0.22, 1, 0.36, 1);

      &.is-no-nav {
        bottom: 30px;
      }

      .ex-fab-icon {
        width: 34px;
        height: 34px;
        flex-shrink: 0;
        display: block;
      }

      .ex-fab-label-wrap {
        display: grid;
        grid-template-columns: 0fr;
        opacity: 0;
        margin-left: 0;
        transition:
          grid-template-columns 0.35s cubic-bezier(0.22, 1, 0.36, 1),
          opacity 0.25s ease,
          margin-left 0.35s cubic-bezier(0.22, 1, 0.36, 1);
      }

      .ex-fab-label {
        overflow: hidden;
        white-space: nowrap;
        font-size: $font-size-sm;
        font-weight: $font-weight-semibold;
      }

      &.is-expanded {
        padding: 0 24px 0 18px;

        .ex-fab-label-wrap {
          grid-template-columns: 1fr;
          opacity: 1;
          margin-left: 8px;
        }
      }

      &:hover:not(:disabled) {
        background-color: $primary-hover;
        transform: translateY(-2px);
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.4);
      }

      &:active:not(:disabled) {
        background-color: $primary-active;
        transform: scale(0.94);
      }

      &:focus-visible {
        outline: 3px solid $text-primary;
        outline-offset: 3px;
      }

      &:disabled {
        opacity: $opacity-disabled;
        cursor: not-allowed;
        pointer-events: none;
      }
    }

    @media (min-width: $breakpoint-md) {
      .ex-fab-create {
        right: 38px;
        bottom: 30px;
      }
    }

    /* Desktop: expand on hover to show the text */
    @media (hover: hover) and (pointer: fine) {
      .ex-fab-create:hover:not(:disabled) {
        padding: 0 24px 0 18px;

        .ex-fab-icon {
          transform: rotate(90deg);
        }

        .ex-fab-label-wrap {
          grid-template-columns: 1fr;
          opacity: 1;
          margin-left: 8px;
        }
      }
    }
  `]
})
export class CreateFab implements OnChanges, OnDestroy {
  @Input() text = '';
  @Input() label = 'Create new';
  @Input() noBottomNav = false;
  @Input() disabled = false;
  @Input() collapseDelay = 2000;
  @Output() clicked = new EventEmitter<void>();

  isExpanded = signal(false);
  private collapseTimer?: ReturnType<typeof setTimeout>;

  constructor(private cdr: ChangeDetectorRef) {}

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['text']) {
      this.showOnMobileLoad();
    }
  }

  private showOnMobileLoad(): void {
    this.clearTimer();

    if (!this.text) {
      this.isExpanded.set(false);
      return;
    }

    const isMobile = typeof window !== 'undefined' && window.matchMedia('(hover: none)').matches;
    if (!isMobile) {
      this.isExpanded.set(false);
      return;
    }

    this.isExpanded.set(true);
    this.cdr.detectChanges();

    this.collapseTimer = setTimeout(() => {
      this.isExpanded.set(false);
      this.cdr.detectChanges();
    }, this.collapseDelay);
  }

  private clearTimer(): void {
    if (this.collapseTimer) {
      clearTimeout(this.collapseTimer);
      this.collapseTimer = undefined;
    }
  }

  ngOnDestroy(): void {
    this.clearTimer();
  }
}