import { ComponentFixture, TestBed } from '@angular/core/testing';
import { TransactionEx } from './transaction-ex';

describe('TransactionEx', () => {
  let component: TransactionEx;
  let fixture: ComponentFixture<TransactionEx>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [TransactionEx],
    }).compileComponents();

    fixture = TestBed.createComponent(TransactionEx);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
