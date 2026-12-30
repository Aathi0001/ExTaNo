from datetime import timedelta
import calendar

from app.models.expense import Transaction

# RECURRING DATE CALCULATION

def _advance_due_date(current_date: date, frequency: str, start_date: date) -> date:
    if frequency == "daily":
        return current_date + timedelta(days=1)

    if frequency == "weekly":
        return current_date + timedelta(days=7)

    months_to_add = {
        "monthly": 1,
        "quarterly": 3,
        "yearly": 12
    }

    if frequency not in months_to_add:
        raise ValueError(f"Unsupported recurring frequency: {frequency}")

    total_months = current_date.year * 12 + current_date.month - 1 + months_to_add[frequency]
    year, month_index = divmod(total_months, 12)
    month = month_index + 1

    start_month_last_day = calendar.monthrange(start_date.year, start_date.month)[1]
    target_month_last_day = calendar.monthrange(year, month)[1]

    if start_date.day == start_month_last_day:
        day = target_month_last_day
    else:
        day = min(start_date.day, target_month_last_day)

    return date(year, month, day)


# GENERATE DUE RECURRING TRANSACTIONS

def sync_due_recurring_transactions(db: Session, user_id: int) -> int:
    today = date.today()

    rules = db.query(RecurringTransaction).filter(
        RecurringTransaction.user_id == user_id,
        RecurringTransaction.is_active.is_(True),
        RecurringTransaction.next_due_date <= today
    ).order_by(RecurringTransaction.next_due_date.asc()).all()

    created = 0

    try:
        for rule in rules:
            while rule.next_due_date <= today:
                due_date = rule.next_due_date

                if rule.end_date and due_date > rule.end_date:
                    rule.is_active = False
                    break

                if rule.last_generated_date != due_date:
                    transaction = Transaction(
                        user_id=user_id,
                        title=rule.title,
                        transaction_type=rule.transaction_type,
                        amount=rule.amount,
                        category_id=rule.category_id,
                        account_id=rule.account_id,
                        payment_method_id=rule.payment_method_id,
                        recurring_transaction_id=rule.id,
                        transaction_date=datetime.combine(due_date, time.min, tzinfo=timezone.utc),
                        description=rule.description,
                        status="completed"
                    )

                    db.add(transaction)
                    rule.last_generated_date = due_date
                    created += 1

                next_date = _advance_due_date(due_date, rule.frequency, rule.start_date)

                if next_date <= due_date:
                    raise ValueError(f"Recurring schedule did not advance for rule {rule.id}")

                rule.next_due_date = next_date

                if rule.end_date and next_date > rule.end_date:
                    rule.is_active = False
                    break

        db.commit()
        return created

    except Exception:
        db.rollback()
        raise
