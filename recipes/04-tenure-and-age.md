# 04 · Tenure and age

Both are measured for the people active at the end of the selected period, as at that date.

```dax
Average Tenure (years) =
VAR _end = MAX ( Dates[Date] )
RETURN
    AVERAGEX (
        FILTER (
            Employees,
            Employees[HireDate] <= _end
                && ( ISBLANK ( Employees[TerminationDate] ) || Employees[TerminationDate] > _end )
        ),
        DATEDIFF ( Employees[HireDate], _end, DAY ) / 365.25
    )

Average Age (years) =
VAR _end = MAX ( Dates[Date] )
RETURN
    AVERAGEX (
        FILTER (
            Employees,
            Employees[HireDate] <= _end
                && ( ISBLANK ( Employees[TerminationDate] ) || Employees[TerminationDate] > _end )
        ),
        DATEDIFF ( Employees[BirthDate], _end, DAY ) / 365.25
    )
```

## Tenure bands for a distribution chart

Measures cannot be put on an axis, so bands need a calculated column. Because it is fixed at today's data refresh, use it for "current workforce" pages only.

```dax
// Calculated column on Employees, not a measure
Tenure Band =
VAR _asOf = MAX ( Dates[Date] )
VAR _end = IF ( ISBLANK ( Employees[TerminationDate] ), _asOf, Employees[TerminationDate] )
VAR _years = DATEDIFF ( Employees[HireDate], _end, DAY ) / 365.25
RETURN
    SWITCH (
        TRUE (),
        _years < 1, "1. Under 1 year",
        _years < 3, "2. 1-3 years",
        _years < 5, "3. 3-5 years",
        _years < 10, "4. 5-10 years",
        "5. 10+ years"
    )
```

Add this as a **calculated column** on `Employees` (not a measure). In a calculated column, `MAX ( Dates[Date] )` returns the last date in the `Dates` table, because there are no report filters at refresh time.

## Check against the expected values

| Measure | FY2024-25 | Calendar 2025 |
|---|---:|---:|
| Average Tenure (years) | 4.81 | 4.76 |
| Average Age (years) | 37.84 | 37.82 |

## Pitfalls

- `DATEDIFF ( ..., YEAR )` counts calendar-year boundaries crossed, not completed years: someone hired on 31 Dec and measured on 1 Jan would have a "tenure" of 1. Divide days by 365.25 instead, as above.
