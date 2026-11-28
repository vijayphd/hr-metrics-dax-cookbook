# 07 · Absence

`Absences` has one row per employee per working day absent, with a `SpellID` grouping consecutive days of one absence.

```dax
Absence Days =
COUNTROWS ( Absences )

Workdays =
CALCULATE ( COUNTROWS ( Dates ), Dates[IsWorkday] = TRUE () )

Absence Rate =
DIVIDE ( [Absence Days], [Average Headcount] * [Workdays] )

Absence Days per Employee =
DIVIDE ( [Absence Days], [Average Headcount] )

Absence Spells =
DISTINCTCOUNT ( Absences[SpellID] )
```

The absence rate is the share of scheduled working days lost: absence days divided by (average headcount × working days in the period).

## Bradford Factor

The Bradford Factor weights frequent short absences more heavily than one long one: **B = S² × D**, where S is the number of spells and D the total days, per employee over a rolling period (usually 52 weeks).

```dax
Bradford Factor =
SUMX (
    VALUES ( Employees[EmployeeID] ),
    VAR _spells = CALCULATE ( DISTINCTCOUNT ( Absences[SpellID] ) )
    VAR _days = CALCULATE ( COUNTROWS ( Absences ) )
    RETURN _spells * _spells * _days
)
```

Show it in a table with `Employees[EmployeeID]` as rows and a 12-month date filter. At employee level it is the Bradford score; at higher levels it sums the scores, which is rarely meaningful, so use it only in employee-level tables.

## Check against the expected values

| Measure | FY2024-25 | Calendar 2025 |
|---|---:|---:|
| Absence Days | 5,059 | 5,081 |
| Absence Rate | 1.90% | 1.84% |

## Pitfalls

- Treat the Bradford Factor as a prompt for a supportive conversation, not as an automatic trigger for discipline; it penalises people with chronic conditions and can conflict with disability and medical-leave rules.
- `Workdays` here is Monday to Friday. For six-day weeks or shift rosters, set `IsWorkday` accordingly in the `Dates` table.
