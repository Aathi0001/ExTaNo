import { ComponentFixture, TestBed } from '@angular/core/testing';
import { AccountEx } from './account-ex';

describe('AccountEx', () => {
  let component: AccountEx;
  let fixture: ComponentFixture<AccountEx>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [AccountEx],
    }).compileComponents();

    fixture = TestBed.createComponent(AccountEx);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
