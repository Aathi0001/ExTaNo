"Use compact code formatting. Don't wrap a single statement, HTML element, or attribute across multiple lines. But maintain normal code block structure, with methods, conditions and loops formatted on separate lines."



How to use icons in other components?
There are two different situations.
A. Just displaying an icon
Suppose you want to display a wallet icon in the Accounts component.

Step 1: Import the component in account.ts.
import { AppIconsComponent } from '../../shared/app-icons';


Add it to the standalone component:
imports: [AppIconsComponent]


Step 2: Use it in account.html.
<app-icon name="wallet"></app-icon>


To customise its appearance:
<app-icon name="wallet" [width]="24" [height]="24" fill="none" stroke="currentColor" [strokeWidth]="2"></app-icon>


You don't need to load the JSON files manually. The icon component already uses the shared service.
B. Searching icons by name and tags
Suppose the Category component needs its icon selection search.

Step 1: Import the service.
import { AppIconsService, AppIconsComponent } from '../../shared/app-icons';


Step 2: Inject the service.
constructor(private iconService: AppIconsService) {}


Step 3: Load the data.
ngOnInit(): void {
    this.iconService.loadIcons().subscribe(() => {
        this.iconNames = this.iconService.getIconNames();
        this.cdr.detectChanges();
    });
}


Step 4: Search icons.
get filteredIcons(): string[] {
    return this.iconService.searchIcons(this.iconSearch);
}


Step 5: Display the results.
@for (icon of filteredIcons; track icon) {
    <button type="button" (click)="selectIcon(icon)">
        <app-icon [name]="icon"></app-icon>
        <span>{{ icon }}</span>
    </button>
}
