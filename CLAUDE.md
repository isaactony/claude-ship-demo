# Orders API: conventions

- Money is always integer cents. Never use floats for money.
- Every SQL query uses `?` parameters. String formatting or f-strings in SQL is a bug.
- Every endpoint that reads or writes customer data depends on `current_customer`.
  Anything under `app/payments/` must depend on `require_admin`.
- Customers may only ever see their own orders.
- Every behaviour change ships with a test. CI runs `pytest -q`.
