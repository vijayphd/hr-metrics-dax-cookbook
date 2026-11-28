# 03 · Turnover and retention

## Turnover rate

The standard definition: terminations in the period divided by average headcount in the period.

```dax
Turnover Rate =
DIVIDE ( [Terminations], [Average Headcount] )

Voluntary Turnover Rate =
DIVIDE ( [Voluntary Terminations], [Average Headcount] )
```

## Annualised turnover

Turnover for a month or a quarter is not comparable with a yearly figure. Scale it by the number of days in the period.

```dax
Annualised Turnover Rate =
[Turnover Rate] * DIVIDE ( 365, COUNTROWS ( Dates ) )
```

For a full year the factor is 1 (365 ÷ 365); in a leap year, 365 ÷ 366.

## Rolling 12-month turnover

The most useful trend line for a monthly chart: each point is the turnover of the twelve months ending at that point.

```dax
Rolling 12M Turnover Rate =
VAR _end = MAX ( Dates[Date] )
RETURN
    CALCULATE (
        DIVIDE ( [Terminations], [Average Headcount] ),
        DATESINPERIOD ( Dates[Date], _end, -12, MONTH )
    )
```

## Retention rate

Of the people employed at the start of the period, the share still employed at the end. Unlike turnover, it ignores people who joined and left within the period.

```dax
Retention Rate =
VAR _start = MIN ( Dates[Date] ) - 1
VAR _end = MAX ( Dates[Date] )
VAR _stayed =
    CALCULATE (
        COUNTROWS ( Employees ),
        Employees[HireDate] <= _start,
        OR ( ISBLANK ( Employees[TerminationDate] ), Employees[TerminationDate] > _end )
    )
RETURN
    DIVIDE ( _stayed, [Headcount Start] )
```

## First-year attrition

Of the people hired in the period, the share who left within 365 days of joining. A key signal of hiring and onboarding quality.

```dax
First-Year Attrition =
VAR _earlyLeavers =
    CALCULATE (
        COUNTROWS (
            FILTER (
                Employees,
                NOT ISBLANK ( Employees[TerminationDate] )
                    && DATEDIFF ( Employees[HireDate], Employees[TerminationDate], DAY ) < 365
            )
        ),
        USERELATIONSHIP ( Dates[Date], Employees[HireDate] )
    )
RETURN
    DIVIDE ( _earlyLeavers, [Hires] )
```

This is only complete for hiring cohorts that joined at least a year before the end of your data. For recent cohorts it is understated, because some of those hires have not yet had a full year in which to leave.

## Check against the expected values

| Measure | FY2024-25 | Calendar 2025 |
|---|---:|---:|
| Turnover Rate | 15.89% | 18.32% |
| Voluntary Turnover Rate | 12.85% | 14.54% |
| Annualised Turnover Rate | 15.89% | 18.32% |
| Rolling 12M Turnover Rate | 15.89% | 18.32% |
| Retention Rate | 86.13% | 84.19% |
| First-Year Attrition | 24.76% | 12.30% |

The calendar-2025 first-year attrition is lower only because most 2025 hires have not yet completed a year: the censoring problem described above.

## Pitfalls

- **Never average monthly turnover rates** to get a yearly rate. Use the yearly measure, or the rolling 12-month measure.
- Benchmarks differ by industry and by definition (some firms exclude involuntary exits or interns). State your definition next to the number.
