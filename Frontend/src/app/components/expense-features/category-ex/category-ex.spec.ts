import { ComponentFixture, TestBed } from '@angular/core/testing';
import { CategoryEx } from './category-ex';

describe('CategoryEx', () => {
  let component: CategoryEx;
  let fixture: ComponentFixture<CategoryEx>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CategoryEx],
    }).compileComponents();

    fixture = TestBed.createComponent(CategoryEx);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
