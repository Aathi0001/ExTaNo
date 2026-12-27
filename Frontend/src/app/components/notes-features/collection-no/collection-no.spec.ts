import { ComponentFixture, TestBed } from '@angular/core/testing';
import { CollectionNo } from './collection-no';

describe('CollectionNo', () => {
  let component: CollectionNo;
  let fixture: ComponentFixture<CollectionNo>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CollectionNo],
    }).compileComponents();

    fixture = TestBed.createComponent(CollectionNo);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
