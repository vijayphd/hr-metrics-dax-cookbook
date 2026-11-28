# 08 · Training and development

```dax
Training Hours =
SUM ( Training[Hours] )

Training Cost =
SUM ( Training[Cost] )

Training Hours per Employee =
DIVIDE ( [Training Hours], [Average Headcount] )

Training Cost per Employee =
DIVIDE ( [Training Cost], [Average Headcount] )

Employees Trained =
DISTINCTCOUNT ( Training[EmployeeID] )

Share of Workforce Trained =
DIVIDE ( [Employees Trained], [Average Headcount] )
```

`Share of Workforce Trained` can slightly exceed what you expect in high-turnover periods, because people who trained and then left are counted in the numerator. For a stricter version, count only trainees who are active at period end.

## Check against the expected values

| Measure | FY2024-25 | Calendar 2025 |
|---|---:|---:|
| Training Hours | 20,028 | 20,944 |
| Training Hours per Employee | 19.65 | 19.78 |
| Training Cost per Employee | 16,446 | 16,561 |

## Pitfalls

- Mandatory compliance courses (for example, POSH awareness) inflate hours without saying much about development. Add a course-type column and show compliance and development separately.
