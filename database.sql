-- Illustrative bank repricing schedule (million TRY).
CREATE TABLE repricing_positions (
    id INTEGER PRIMARY KEY,
    position TEXT NOT NULL,
    side TEXT NOT NULL CHECK (side IN ('Asset', 'Liability')),
    amount REAL NOT NULL CHECK (amount >= 0),
    repricing_days INTEGER NOT NULL CHECK (repricing_days >= 0)
);

INSERT INTO repricing_positions VALUES
    (1, 'Variable-rate business loans', 'Asset', 350, 30),
    (2, 'Variable-rate retail loans', 'Asset', 250, 90),
    (3, 'Fixed-rate loans', 'Asset', 300, 540),
    (4, 'Short-term deposits', 'Liability', 500, 30),
    (5, 'Term deposits', 'Liability', 300, 180),
    (6, 'Long-term borrowing', 'Liability', 100, 730);

-- Separate contractual principal cash-flow schedule (million TRY).
-- Repricing does not necessarily mean a cash flow occurs.
CREATE TABLE liquidity_cashflows (
    id INTEGER PRIMARY KEY,
    description TEXT NOT NULL,
    direction TEXT NOT NULL CHECK (direction IN ('Inflow', 'Outflow')),
    amount REAL NOT NULL CHECK (amount >= 0),
    maturity_days INTEGER NOT NULL CHECK (maturity_days >= 0)
);

INSERT INTO liquidity_cashflows VALUES
    (1, 'Loan repayments', 'Inflow', 100, 30),
    (2, 'Deposit maturities', 'Outflow', 180, 30),
    (3, 'Loan repayments', 'Inflow', 150, 90),
    (4, 'Deposit maturities', 'Outflow', 200, 90),
    (5, 'Loan repayments', 'Inflow', 250, 180),
    (6, 'Deposit maturities', 'Outflow', 150, 180),
    (7, 'Loan repayments', 'Inflow', 350, 365),
    (8, 'Deposit maturities', 'Outflow', 300, 365),
    (9, 'Long-term loan repayment', 'Inflow', 50, 540),
    (10, 'Long-term borrowing repayment', 'Outflow', 70, 730);
