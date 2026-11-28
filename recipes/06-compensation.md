# 06 · Compensation

`Employees[AnnualSalary]` in this dataset is each person's *current* salary (a snapshot). Measures therefore describe pay for the people active at period end, at today's pay. For pay history, add a `SalaryHistory` table with effective dates.

## Average and median salary

```dax
Average Salary =
VAR _end = MAX ( Dates[Date] )
RETURN
    AVERAGEX (
        FILTER (
            Employees,
            Employees[HireDate] <= _end
                && ( ISBLANK ( Employees[TerminationDate] ) || Employees[TerminationDate] > _end )
        ),
        Employees[AnnualSalary]
    )

Median Salary =
VAR _end = MAX ( Dates[Date] )
RETURN
    MEDIANX (
        FILTER (
            Employees,
            Employees[HireDate] <= _end
                && ( ISBLANK ( Employees[TerminationDate] ) || Employees[TerminationDate] > _end )
        ),
        Employees[AnnualSalary]
    )
```

## Gender pay gap

The raw (unadjusted) gap: how much less, in percent, the median woman earns than the median man.

```dax
Gender Pay Gap (median) =
1 - DIVIDE (
    CALCULATE ( [Median Salary], Employees[Gender] = "Female" ),
    CALCULATE ( [Median Salary], Employees[Gender] = "Male" )
)
```

A raw gap mixes two things: women being under-represented in senior roles, and unequal pay for comparable work. Slice by `Employees[JobLevel]` to see the gap *within* each level. For a proper adjusted gap, use a regression (see the pay-equity audit in [people-analytics-projects](https://github.com/vijayphd/people-analytics-projects)).

## Compa-ratio

Salary divided by the midpoint of the employee's pay band. 1.00 means paid at the midpoint; below 0.90 or above 1.10 usually triggers a review.

```dax
Average Compa-Ratio =
VAR _end = MAX ( Dates[Date] )
RETURN
    AVERAGEX (
        FILTER (
            Employees,
            Employees[HireDate] <= _end
                && ( ISBLANK ( Employees[TerminationDate] ) || Employees[TerminationDate] > _end )
        ),
        DIVIDE ( Employees[AnnualSalary], RELATED ( PayBands[BandMid] ) )
    )

Below Band Minimum =
VAR _end = MAX ( Dates[Date] )
RETURN
    COUNTROWS (
        FILTER (
            Employees,
            Employees[HireDate] <= _end
                && ( ISBLANK ( Employees[TerminationDate] ) || Employees[TerminationDate] > _end )
                && Employees[AnnualSalary] < RELATED ( PayBands[BandMin] )
        )
    )
```

`RELATED` works because `Employees` is on the many side of the `PayBands[JobLevel]` relationship.

## Check against the expected values

| Measure | FY2024-25 | Calendar 2025 |
|---|---:|---:|
| Average Salary | 878,378 | 879,096 |
| Median Salary | 695,000 | 708,000 |
| Gender Pay Gap (median) | 23.06% | 15.36% |
| Average Compa-Ratio | 1.02 | 1.02 |

## Pitfalls

- Use **medians** for pay; a handful of senior salaries move the mean a lot.
- The repeated "active at end" filter appears in several measures. In your own model you can move it into a single calculation group or a helper table, but repeating it keeps each recipe self-contained.
