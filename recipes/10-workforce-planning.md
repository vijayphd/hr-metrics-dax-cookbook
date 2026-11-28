# 10 · Workforce planning

```dax
Budgeted Headcount =
SUM ( Departments[BudgetedHeadcount] )

Vacancy Rate =
DIVIDE ( [Budgeted Headcount] - [Headcount], [Budgeted Headcount] )

Net Hiring Needed =
MAX ( 0, [Budgeted Headcount] - [Headcount] )

Replacement Hires Needed (next 12 months) =
ROUND ( [Headcount] * [Rolling 12M Turnover Rate], 0 )
```

`Replacement Hires Needed` is a simple planning estimate: if turnover continues at the rate of the last twelve months, this many people will need replacing over the next twelve, on top of any net growth.

Because `Departments` filters `Employees` through the relationship, all of these work in a department table or with a department slicer.

## Check against the expected values

| Measure | FY2024-25 | Calendar 2025 |
|---|---:|---:|
| Vacancy Rate | 8.05% | 3.63% |

## Pitfalls

- The budget here is a single number per department. Real plans vary by month; add a `HeadcountPlan` table with department, month and planned headcount, related to `Dates[MonthStart]` and `Departments`, for plan-versus-actual charts.
