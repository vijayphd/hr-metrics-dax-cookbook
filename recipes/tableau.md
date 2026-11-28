# Tableau equivalents

Tableau has no measures table or `USERELATIONSHIP`, so HR metrics are usually built from parameters and row-level calculated fields on the `Employees` table. These cover the core metrics. Join `PayBands` to `Employees` on `JobLevel` (a relationship in the data model is fine).

## Parameters

Create three date parameters: **As-of Date** (for snapshots such as headcount), **Period Start** and **Period End** (for events such as terminations).

## Calculated fields

```text
// Is Active (at the as-of date)
[Hire Date] <= [As-of Date]
AND (ISNULL([Termination Date]) OR [Termination Date] > [As-of Date])

// Headcount
SUM(IIF([Is Active], 1, 0))

// Active at Period Start (the day before the period)
[Hire Date] <= DATEADD('day', -1, [Period Start])
AND (ISNULL([Termination Date]) OR [Termination Date] > DATEADD('day', -1, [Period Start]))

// Headcount Start
SUM(IIF([Active at Period Start], 1, 0))

// Terminated in Period
[Termination Date] >= [Period Start] AND [Termination Date] <= [Period End]

// Terminations
SUM(IIF([Terminated in Period], 1, 0))

// Turnover Rate (simple average headcount; set As-of Date = Period End)
[Terminations] / (([Headcount Start] + [Headcount]) / 2)

// Tenure Years (use with AVG)
IF [Is Active] THEN DATEDIFF('day', [Hire Date], [As-of Date]) / 365.25 END

// Compa-Ratio (use with AVG)
IF [Is Active] THEN [Annual Salary] / [Band Mid] END

// Gender Pay Gap (median)
1 - {FIXED : MEDIAN(IF [Is Active] AND [Gender] = "Female" THEN [Annual Salary] END)}
  / {FIXED : MEDIAN(IF [Is Active] AND [Gender] = "Male" THEN [Annual Salary] END)}
```

## Notes

- The turnover rate above uses (start + end) ÷ 2 as the average headcount, so it differs slightly from the Power BI recipe, which averages month-end headcounts. For a monthly average in Tableau, build a date scaffold (a table of month-end dates cross-joined to `Employees`) and count active rows per month.
- `{FIXED : ...}` ignores dimension filters unless they are added to context (right-click the filter → **Add to Context**). Add department or location filters to context when slicing the pay gap.
