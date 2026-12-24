import { Component, Input, OnChanges, OnInit, SimpleChanges, Injectable, ChangeDetectorRef } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { Observable, forkJoin, of } from 'rxjs';
import { catchError, map, shareReplay, tap } from 'rxjs/operators';
import { SVG_ICONS } from './svg-icons';

type IconNode = [string, Record<string, string | number | boolean>];

@Injectable({ providedIn: 'root' })
export class AppIconsService {
    private iconNodes: Record<string, IconNode[]> = {};
    private iconTags: Record<string, string[]> = {};
    private iconCache: Record<string, SafeHtml> = {};
    private iconNames: string[] = [];
    private loading$?: Observable<void>;

    constructor(private http: HttpClient, private sanitizer: DomSanitizer) {}

    loadIcons(): Observable<void> {
        if (!this.loading$) {
            this.loading$ = forkJoin({
                icons: this.http.get<Record<string, IconNode[]>>('assets/icon-nodes.json'),
                tags: this.http.get<Record<string, string[]>>('assets/tags.json')
            }).pipe(
                tap(data => {
                    this.iconNodes = data.icons;
                    this.iconTags = data.tags;
                    this.iconNames = Object.keys(data.tags).filter(icon => !!data.icons[icon]);
                }),
                map(() => undefined),
                catchError(error => {
                    console.error('Unable to load icon definitions:', error);
                    return of(undefined);
                }),
                shareReplay(1)
            );
        }
        return this.loading$;
    }

    getIconNames(): string[] {
        return this.iconNames;
    }

    searchIcons(searchTerm: string): string[] {
        const search = searchTerm.trim().toLowerCase();
        if (!search) return [];
        return this.iconNames.filter(icon => icon.toLowerCase().includes(search) || (this.iconTags[icon] || []).some(tag => tag.toLowerCase().includes(search)));
    }

    getIconSvg(iconName: string | null): SafeHtml {
        const name = iconName || 'tag';
        if (this.iconCache[name]) return this.iconCache[name];

        const customIcon = SVG_ICONS[name];
        if (customIcon) {
            this.iconCache[name] = this.sanitizer.bypassSecurityTrustHtml(customIcon);
            return this.iconCache[name];
        }

        const nodes = this.iconNodes[name] || this.iconNodes['tag'];
        if (!nodes) return this.sanitizer.bypassSecurityTrustHtml('');

        const allowedTags = ['path', 'circle', 'line', 'polyline', 'polygon', 'rect', 'ellipse'];
        const allowedAttributes = ['d', 'cx', 'cy', 'r', 'x', 'y', 'x1', 'y1', 'x2', 'y2', 'points', 'width', 'height', 'rx', 'ry', 'transform', 'fill', 'stroke', 'strokeWidth', 'strokeLinecap', 'strokeLinejoin', 'opacity', 'fillRule', 'clipRule'];

        const elements = nodes.map(([tag, attributes]) => {
            if (!allowedTags.includes(tag)) return '';
            const attrs = Object.entries(attributes).filter(([key]) => allowedAttributes.includes(key)).map(([key, value]) => {
                const attrName = key.replace(/[A-Z]/g, letter => '-' + letter.toLowerCase());
                const attrValue = String(value).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
                return `${attrName}="${attrValue}"`;
            }).join(' ');
            return `<${tag} ${attrs}></${tag}>`;
        }).join('');

        this.iconCache[name] = this.sanitizer.bypassSecurityTrustHtml(elements);
        return this.iconCache[name];
    }
}

@Component({
    selector: 'app-icon',
    standalone: true,
    template: `<svg [attr.viewBox]="viewBox" [attr.width]="width" [attr.height]="height" [attr.fill]="fill" [attr.stroke]="stroke" [attr.stroke-width]="strokeWidth" [attr.stroke-linecap]="strokeLinecap" [attr.stroke-linejoin]="strokeLinejoin" [innerHTML]="icon"></svg>`,
    styles: [`
        :host { display: inline-flex; align-items: center; justify-content: center; line-height: 0; }
        svg { display: block; flex-shrink: 0; }
    `]
})
export class AppIconsComponent implements OnInit, OnChanges {
    @Input() name = '';
    @Input() width: number | string = 20;
    @Input() height: number | string = 20;
    @Input() viewBox = '0 0 24 24';
    @Input() fill = 'none';
    @Input() stroke = 'currentColor';
    @Input() strokeWidth: number | string = 2;
    @Input() strokeLinecap = 'round';
    @Input() strokeLinejoin = 'round';

    icon: SafeHtml = '';
    constructor(private iconService: AppIconsService, private cdr: ChangeDetectorRef) {}

    ngOnInit(): void {
        this.iconService.loadIcons().subscribe(() => this.updateIcon());
    }

    ngOnChanges(changes: SimpleChanges): void {
        if (changes['name']) this.updateIcon();
    }

    private updateIcon(): void {
        this.icon = this.iconService.getIconSvg(this.name);
	this.cdr.detectChanges();
    }
}

