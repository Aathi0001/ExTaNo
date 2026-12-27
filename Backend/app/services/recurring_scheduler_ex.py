from datetime import date, datetime, timezone
import calendar
from sqlalchemy.orm import Session
from app.models.expense import RecurringTransaction, Transaction  # adjust import


def advance_due_date(current: date, frequency: str) -> date:
    if frequency == "daily":
        from datetime import timedelta
        return current + timedelta(days=1)
    if frequency == "weekly":
        from datetime import timedelta
        return current + timedelta(days=7)
    if frequency == "monthly":
        year = current.year + (current.month // 12)
        month = (current.month % 12) + 1
        day = min(current.day, calendar.monthrange(year, month)[1])
        return date(year, month, day)
    if frequency == "yearly":
        year = current.year + 1
        day = min(current.day, calendar.monthrange(year, current.month)[1])
        return date(year, current.month, day)
    return current


def sync_due_recurring_transactions(db: Session, user_id: int) -> int:
    today = date.today()
    rules = (
        db.query(RecurringTransaction)
        .filter(
            RecurringTransaction.user_id == user_id,
            RecurringTransaction.is_active == True,
            RecurringTransaction.next_due_date <= today,
        )
        .all()
    )

    created = 0
    for rule in rules:
        while rule.next_due_date <= today:
            # Stop if rule has an end_date and we've passed it
            if rule.end_date and rule.next_due_date > rule.end_date:
                rule.is_active = False
                break

            # Guard against duplicate generation for the same due date
            if rule.last_generated_date != rule.next_due_date:
                tx = Transaction(
                    user_id=user_id,
                    title=rule.title,
                    transaction_type=rule.transaction_type,
                    amount=rule.amount,
                    category_id=rule.category_id,
                    account_id=rule.account_id,
                    payment_method_id=rule.payment_method_id,
                    recurring_transaction_id=rule.id,
                    transaction_date=datetime.combine(
                        rule.next_due_date, datetime.min.time(), tzinfo=timezone.utc
                    ),
                    description=rule.description,
                    status="completed",
                )
                db.add(tx)
                rule.last_generated_date = rule.next_due_date
                created += 1

            next_date = advance_due_date(rule.next_due_date, rule.frequency)
            rule.next_due_date = next_date

            if rule.end_date and rule.next_due_date > rule.end_date:
                rule.is_active = False
                break

    if created > 0 or rules:
        db.commit()

    return created