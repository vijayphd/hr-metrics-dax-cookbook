# 05 · Diversity and representation

Shares of the active workforce at the end of the selected period. Both build on `[Headcount]`, so they respond to every slicer.

```dax
Female Share =
DIVIDE ( CALCULATE ( [Headcount], Employees[Gender] = "Female" ), [Headcount] )

Women in Leadership =
DIVIDE (
    CALCULATE ( [Headcount], Employees[Gender] = "Female", Employees[JobLevel] >= 4 ),
    CALCULATE ( [Headcount], Employees[JobLevel] >= 4 )
)

Female Share of Hires =
DIVIDE ( CALCULATE ( [Hires], Employees[Gender] = "Female" ), [Hires] )

Female Share of Exits =
DIVIDE ( CALCULATE ( [Terminations], Employees[Gender] = "Female" ), [Terminations] )
```

Comparing the female share of hires, of exits and of the workforce shows whether representation is improving: if women are a larger share of exits than of the workforce, hiring alone will not close the gap.

## Representation by level ("the pipeline")

Put `Employees[JobLevel]` on the axis of a 100% stacked bar and `[Headcount]` as the value, with `Employees[Gender]` as the legend. The share of women usually falls as level rises; the chart makes the drop-off point visible.

## Check against the expected values

| Measure | FY2024-25 | Calendar 2025 |
|---|---:|---:|
| Female Share | 37.15% | 37.92% |
| Women in Leadership (level 4-5) | 26.73% | 28.57% |

## Pitfalls

- Small groups: with fewer than about 20 people in a cell, one hire or exit swings a percentage by several points. Show counts next to shares.
- Report only categories the organisation records consistently and with consent; never infer protected characteristics.
