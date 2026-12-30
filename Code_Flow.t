Dashboard Load -> Recurring transaction (Generate all due transactions that havent been generated yet.) -> Budget recalculation (Update budget spending snapshots affected by the generated transactions.) -> Budget period synchronization (Close ended budgets and create the next periods for repeating budgets.) -> Load dashboard data (Return the updated dashboard information.)

=========================


For Budget Repeat - Give first budget as the parent for every subsequent period ok right 
Eg., 
January budget
Root budget
id = 101 · parent_budget_id = NULL

February budget
id = 102 · parent_budget_id = 101

March budget
id = 103 · parent_budget_id = 101

And here i use the same parent_id -> If user delete the parent_budget then the id is waste so, to avoid Dont allow to delete the budget that have been calcuated -> where allow only the budget that are currently ongoing and not yet calcuated 


============================

Historical transactions and Budget Limits

So, when user create or edit or delete any transaction then recalculate will happen and also the current budget also get updated.

When user create or edit or delete any transaction then find the [budget - based on - category, time period & status] and update - [budget & budget_category - spent and remaining details] 

If user edit then find that what got edited, category or status or amount or transaction type then recalcuate the budget & budget_category - spent & remaining details 

So, Finally

Dashboard opens	- sync_ended_budgets()	- Close ended periods and generate next periods
Budget list opens - sync_ended_budgets() - Ensure budget periods are up to date
Budget details open - sync_ended_budgets() - Ensure the requested budget period status is up to date
Create budget - recalculate_budget_snapshot() - Calculate existing transactions for the new budget
Edit budget configuration - recalculate_budget_snapshot() - Refresh calculations after allocation or period changes
Create transaction - update_budget_for_transaction() - Add its contribution to matching budgets
Edit transaction - update_budget_for_transaction() - Reverse old contribution and apply new contribution
Delete transaction - update_budget_for_transaction() - Reverse its previous contribution
Close budget - No full calculation normally - Preserve final snapshot and mark it closed

