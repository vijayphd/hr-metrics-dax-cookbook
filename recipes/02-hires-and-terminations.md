# 02 · Hires and terminations

Counts of events in a period. Each uses `USERELATIONSHIP` to switch on the inactive relationship between `Dates` and the relevant `Employees` date for the duration of the calculation (see [00 · Data model](00-data-model.md)).

```dax
Hires =
CALCULATE (
    COUNTROWS ( Employees ),
    USERELATIONSHIP ( Dates[Date], Employees[HireDate] )
)

Terminations =
CALCULATE (
    COUNTROWS ( Employees ),
    USERELATIONSHIP ( Dates[Date], Employees[TerminationDate] )
)

Voluntary Terminations =
CALCULATE ( [Terminations], Employees[TerminationType] = "Voluntary" )

Involuntary Terminations =
CALCULATE ( [Terminations], Employees[TerminationType] = "Involuntary" )
```

## Financial-year-to-date (India, April to March)

`TOTALYTD` takes a year-end date as its last argument. For an Indian financial year ending 31 March, pass `"3/31"` (month/day, as in the Microsoft documentation).

```dax
Hires FYTD =
TOTALYTD ( [Hires], Dates[Date], "3/31" )

Terminations FYTD =
TOTALYTD ( [Terminations], Dates[Date], "3/31" )
```

## Check against the expected values

| Measure | FY2024-25 | Calendar 2025 |
|---|---:|---:|
| Hires | 206 | 252 |
| Terminations | 162 | 194 |
| Voluntary Terminations | 131 | 154 |

## Pitfalls

- Employees without a termination date have a blank `TerminationDate`; they fall on the blank row of the relationship and are never counted as terminations, which is correct.
- Rehires: if your HRIS reuses the same employee ID for a returning employee, the `Employees` table needs one row per *employment spell* (with a separate spell ID as the key) for these counts to be right.
