import { ComponentFixture, TestBed } from '@angular/core/testing';
import { BudgetLimitEx } from './budget-limit-ex';

describe('BudgetLimitEx', () => {
  let component: BudgetLimitEx;
  let fixture: ComponentFixture<BudgetLimitEx>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [BudgetLimitEx],
    }).compileComponents();

    fixture = TestBed.createComponent(BudgetLimitEx);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
