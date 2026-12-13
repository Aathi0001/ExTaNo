import { ComponentFixture, TestBed } from '@angular/core/testing';
import { TagEx } from './tag-ex';

describe('TagEx', () => {
  let component: TagEx;
  let fixture: ComponentFixture<TagEx>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [TagEx],
    }).compileComponents();

    fixture = TestBed.createComponent(TagEx);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
