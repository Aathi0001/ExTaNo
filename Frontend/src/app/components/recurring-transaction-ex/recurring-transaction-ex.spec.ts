import { ComponentFixture, TestBed } from '@angular/core/testing';
import { RecurringTransactionEx } from './recurring-transaction-ex';

describe('RecurringTransactionEx', () => {
  let component: RecurringTransactionEx;
  let fixture: ComponentFixture<RecurringTransactionEx>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [RecurringTransactionEx],
    }).compileComponents();

    fixture = TestBed.createComponent(RecurringTransactionEx);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
