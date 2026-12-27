import { ComponentFixture, TestBed } from '@angular/core/testing';
import { RecentNo } from './recent-no';

describe('RecentNo', () => {
  let component: RecentNo;
  let fixture: ComponentFixture<RecentNo>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [RecentNo],
    }).compileComponents();

    fixture = TestBed.createComponent(RecentNo);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
