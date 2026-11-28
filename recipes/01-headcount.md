# 01 · Headcount

Headcount is "how many people were employed on a date". Because an employee is active between two dates, it cannot be a simple count filtered by a date relationship; the measure reads the selected period and filters `Employees` itself.

**Convention used throughout:** `TerminationDate` is the employee's last day. A person is counted as active at the end of day *d* if they were hired on or before *d* and have not left by the end of *d*, that is, `TerminationDate` is blank or later than *d*.

## Headcount (at period end)

```dax
Headcount =
VAR _end = MAX ( Dates[Date] )
RETURN
    CALCULATE (
        COUNTROWS ( Employees ),
        Employees[HireDate] <= _end,
        OR ( ISBLANK ( Employees[TerminationDate] ), Employees[TerminationDate] > _end )
    )
```

In a monthly chart (`Dates[MonthStart]` on the axis) this gives month-end headcount. Department, gender and location slicers work because those filters reach `Employees` directly.

## Headcount Start (at the day before the period)

```dax
Headcount Start =
VAR _start = MIN ( Dates[Date] ) - 1
RETURN
    CALCULATE (
        COUNTROWS ( Employees ),
        Employees[HireDate] <= _start,
        OR ( ISBLANK ( Employees[TerminationDate] ), Employees[TerminationDate] > _start )
    )
```

## Average Headcount (month-end average)

The denominator for turnover, absence and training rates. Averaging the month-end headcounts is more robust than (start + end) ÷ 2 when hiring is uneven through the year.

```dax
Average Headcount =
AVERAGEX ( VALUES ( Dates[MonthStart] ), [Headcount] )
```

`[Headcount]` is evaluated once per month in the selection (context transition), each time at that month's last selected date.

## Net Change and year-on-year comparison

```dax
Headcount Net Change = [Headcount] - [Headcount Start]

Headcount PY =
CALCULATE ( [Headcount], SAMEPERIODLASTYEAR ( Dates[Date] ) )

Headcount YoY % =
DIVIDE ( [Headcount] - [Headcount PY], [Headcount PY] )
```

## Check against the expected values

| Measure | FY2024-25 | Calendar 2025 |
|---|---:|---:|
| Headcount | 1,039 | 1,089 |
| Headcount Start | 995 | 1,031 |
| Average Headcount | 1,019.33 | 1,059.00 |

## Pitfalls

- **Do not** create an active relationship from `Dates` to `Employees[HireDate]` and count rows: that counts *hires*, not headcount.
- With no date filter, `MAX ( Dates[Date] )` is the last date in the table (31 Dec 2025), so a card without a slicer shows the latest headcount. That is usually what you want.
- If your HR system records the *first day of absence* after leaving as the termination date, change `>` to `>=` in both measures and document it.
