import { ComponentFixture, TestBed } from '@angular/core/testing';
import { TagNo } from './tag-no';

describe('TagNo', () => {
  let component: TagNo;
  let fixture: ComponentFixture<TagNo>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [TagNo],
    }).compileComponents();

    fixture = TestBed.createComponent(TagNo);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
