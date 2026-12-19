import { Component } from '@angular/core';

@Component({
  imports: [],
  selector: 'app-base-layout',
  styleUrl: './base-layout.scss',
  templateUrl: './base-layout.html',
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

onSearch(event: Event): void { 
	this.searchChange.emit((event.target as HTMLInputElement).value); 
}

}
