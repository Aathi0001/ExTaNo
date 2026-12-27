import { ComponentFixture, TestBed } from '@angular/core/testing';
import { OverviewEx } from './overview-ex';

describe('OverviewEx', () => {
  let component: OverviewEx;
  let fixture: ComponentFixture<OverviewEx>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [OverviewEx],
    }).compileComponents();

    fixture = TestBed.createComponent(OverviewEx);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
