import { Routes } from '@angular/router';
import { Register } from './components/register/register';
import { Login } from './components/login/login';
import { Dashboard } from './components/dashboard/dashboard';
//import { Expense } from './components/expense/expense';
//import { Task } from './components/task/task';
import { Notes } from './components/notes-features/notes/notes';
//import { AccountEx } from './components/account-ex/account-ex';

import { Expense } from './components/expense-features/expense/expense';

import { authGuard } from './guards/auth.guard';

export const routes: Routes = [
  { path: 'register', component: Register },
  { path: 'login', component: Login },
  { path: 'expense', component: Expense, canActivate: [authGuard] },
  //{ path: 'expense/manage/accounts', component: AccountEx },
 // { path: 'task', component: Task },
  { path: 'notes', component: Notes, canActivate: [authGuard] },
  { path: 'dashboard', component: Dashboard, canActivate: [authGuard] },
  
  { path: '', redirectTo: 'register', pathMatch: 'full' }
];
