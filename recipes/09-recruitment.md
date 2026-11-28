# 09 · Recruitment

`Requisitions` has one row per job opening. Its active relationship to `Dates` is on `FilledDate`, so period filters select openings **filled** in the period.

```dax
Positions Filled =
CALCULATE ( COUNTROWS ( Requisitions ), NOT ISBLANK ( Requisitions[FilledDate] ) )

Average Time to Fill (days) =
AVERAGEX (
    FILTER ( Requisitions, NOT ISBLANK ( Requisitions[FilledDate] ) ),
    DATEDIFF ( Requisitions[OpenDate], Requisitions[FilledDate], DAY )
)

Cost per Hire =
DIVIDE (
    CALCULATE ( SUM ( Requisitions[RecruitingCost] ), NOT ISBLANK ( Requisitions[FilledDate] ) ),
    [Positions Filled]
)
```

## Open requisitions at period end

Openings that were open on the last day of the period. This must ignore the `FilledDate` relationship, because open requisitions have no filled date yet.

```dax
Open Requisitions =
VAR _end = MAX ( Dates[Date] )
RETURN
    CALCULATE (
        COUNTROWS ( Requisitions ),
        REMOVEFILTERS ( Dates ),
        Requisitions[OpenDate] <= _end,
        OR ( ISBLANK ( Requisitions[FilledDate] ), Requisitions[FilledDate] > _end )
    )
```

## Check against the expected values

| Measure | FY2024-25 | Calendar 2025 |
|---|---:|---:|
| Average Time to Fill (days) | 36.44 | 36.82 |
| Cost per Hire | 27,146 | 26,167 |
| Open Requisitions (at period end) | 30 | 40 |

## Pitfalls

- Time to fill (requisition opened to offer accepted or joining) and time to hire (candidate applied to offer accepted) are different metrics. Say which one you report.
- Cost per hire should include internal costs (recruiter time, referral bonuses) as well as agency fees for a full picture (see ISO 30414 or SHRM's standard).
