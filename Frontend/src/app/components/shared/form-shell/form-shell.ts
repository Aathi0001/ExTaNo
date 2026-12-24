import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-form-shell',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './form-shell.html',
  styleUrl: './form-shell.scss',
})
export class FormShell {
  @Input() open = false;
  @Input() mode: 'modal' | 'page' = 'modal'; // switch to 'page' anytime later
  @Input() title = '';
  @Input() subtitle = '';
  @Input() saveLabel = 'Save';
  @Input() saving = false;
  @Input() saveDisabled = false;
  @Input() error = '';

  @Output() closed = new EventEmitter<void>();
  @Output() saved = new EventEmitter<void>();
}
