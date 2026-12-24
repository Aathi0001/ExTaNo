import { Component, EventEmitter, Input, Output } from '@angular/core';

@Component({
  selector: 'app-create-fab',
  standalone: true,
  template: `
    <button
      type="button"
      class="ex-fab-create"
      [class.is-no-nav]="noBottomNav"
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

      width: 68px;                          
      height: 68px;                        
      padding: 0;
      border: none;
      border-radius: $radius-full;

      background-color: $primary;
      color: $text-inverse;
      box-shadow: $shadow-lg;

      cursor: pointer;
      user-select: none;
      -webkit-tap-highlight-color: transparent;
      transition: background-color $transition-fast, transform $transition-fast, box-shadow $transition-fast;

      &.is-no-nav {
        bottom: 30px;                      
      }

      .ex-fab-icon {
        width: 34px;                    
        height: 34px;
        display: block;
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

    /* Desktop / Larger screens without bottom nav: keep same 56px size & offset */
    @media (min-width: $breakpoint-md) {
      .ex-fab-create {
        right: 38px;                     
        bottom: 30px;                   
      }
    }
  `]
})
export class CreateFab {
  @Input() label = 'Create new';
  @Input() noBottomNav = false;
  @Input() disabled = false;
  @Output() clicked = new EventEmitter<void>();
}
