import { ComponentFixture, TestBed } from '@angular/core/testing';
import { CreateTransactionEx } from './create-transaction-ex';

describe('CreateTransactionEx', () => {
  let component: CreateTransactionEx;
  let fixture: ComponentFixture<CreateTransactionEx>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CreateTransactionEx],
    }).compileComponents();

    fixture = TestBed.createComponent(CreateTransactionEx);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
