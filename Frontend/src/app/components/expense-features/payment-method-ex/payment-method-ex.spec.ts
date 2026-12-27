import { ComponentFixture, TestBed } from '@angular/core/testing';
import { PaymentMethodEx } from './payment-method-ex';

describe('PaymentMethodEx', () => {
  let component: PaymentMethodEx;
  let fixture: ComponentFixture<PaymentMethodEx>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [PaymentMethodEx],
    }).compileComponents();

    fixture = TestBed.createComponent(PaymentMethodEx);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
