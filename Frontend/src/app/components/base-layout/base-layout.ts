import { Component, EventEmitter, Input, Output } from '@angular/core';
import { AppIconsComponent } from '../shared/app-icons'; // adjust path if needed

@Component({
  selector: 'app-base-layout',
  standalone: true,
  imports: [AppIconsComponent],
  templateUrl: './base-layout.html',
  styleUrl: './base-layout.scss',
})
export class BaseLayout {
  @Input() headerType: 'dashboard' | 'module' = 'module';
  @Input() greeting = 'Good morning';
  @Input() username = '';
  @Input() currentDate = '';
  @Input() title = '';
  @Input() searchPlaceholder = 'Search';
  @Input() searchQuery = '';
  @Input() showSearch = true;

  @Output() searchChange = new EventEmitter<string>();
  @Output() settingsClick = new EventEmitter<void>();
  @Output() notificationsClick = new EventEmitter<void>();

  onSearch(event: Event): void {
    this.searchChange.emit((event.target as HTMLInputElement).value);
  }
}
