<div align="center">

# HR Metrics DAX Cookbook

**DAX recipes for 50 HR measures in Power BI (headcount, turnover, retention, tenure, diversity, pay equity, absence, training and recruitment) with a ready-made HR star schema and an expected value for every measure, so you can check your numbers against a known answer.**

[![check](https://github.com/vijayphd/hr-metrics-dax-cookbook/actions/workflows/check.yml/badge.svg)](https://github.com/vijayphd/hr-metrics-dax-cookbook/actions/workflows/check.yml)
[![Power BI](https://img.shields.io/badge/Power%20BI-DAX-F2C811.svg?logo=powerbi&logoColor=black)](measures.dax)
[![Tableau](https://img.shields.io/badge/Tableau-calculated%20fields-E97627.svg?logo=tableau&logoColor=white)](recipes/tableau.md)
[![License: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey.svg)](LICENSE-DATA)

</div>

HR measures look simple and are easy to get wrong. Headcount is not a count of rows, turnover needs the right denominator, and a monthly average of turnover rates is not a yearly rate. This cookbook gives each metric a clear definition, DAX that follows standard modelling patterns, the pitfalls, and a number to check against.

## How it works

1. **Load the data.** [`data/`](data) holds a synthetic HR star schema for a 1,000-person Indian company, 2022 to 2025: employees with hire and exit dates, a date table with the April-March financial year, departments with budgets, pay bands, absences, training and requisitions.
2. **Build the model** once, following [00 · Data model](recipes/00-data-model.md).
3. **Add the measures** from the recipes, or paste them all from [`measures.dax`](measures.dax).
4. **Check your numbers** against [`expected-values.md`](expected-values.md). Those values are computed independently in pandas by [`generate.py`](generate.py) using the same definitions. If your card shows the same number, the measure is right.

## The recipes

| Recipe | Measures |
|---|---|
| [00 · Data model](recipes/00-data-model.md) | Tables, relationships (including the two inactive ones), date table, measures table |
| [01 · Headcount](recipes/01-headcount.md) | Headcount, Headcount Start, Average Headcount (month-end), Net Change, PY, YoY % |
| [02 · Hires and terminations](recipes/02-hires-and-terminations.md) | Hires, Terminations, Voluntary, Involuntary, FYTD for an April-March year |
| [03 · Turnover and retention](recipes/03-turnover-and-retention.md) | Turnover Rate, Voluntary Turnover, Annualised, Rolling 12-Month, Retention Rate, First-Year Attrition |
| [04 · Tenure and age](recipes/04-tenure-and-age.md) | Average Tenure, Average Age, Tenure Band column |
| [05 · Diversity](recipes/05-diversity.md) | Female Share, Women in Leadership, female share of hires and exits |
| [06 · Compensation](recipes/06-compensation.md) | Average and Median Salary, Gender Pay Gap, Compa-Ratio, Below Band Minimum |
| [07 · Absence](recipes/07-absence.md) | Absence Days, Workdays, Absence Rate, Spells, Bradford Factor |
| [08 · Training](recipes/08-training.md) | Training Hours and Cost, per employee, Share of Workforce Trained |
| [09 · Recruitment](recipes/09-recruitment.md) | Positions Filled, Time to Fill, Cost per Hire, Open Requisitions |
| [10 · Workforce planning](recipes/10-workforce-planning.md) | Budgeted Headcount, Vacancy Rate, Net Hiring Needed, Replacement Hires Needed |
| [Tableau equivalents](recipes/tableau.md) | Parameters and calculated fields for the core metrics |

## A taste

```dax
Headcount =
VAR _end = MAX ( Dates[Date] )
RETURN
    CALCULATE (
        COUNTROWS ( Employees ),
        Employees[HireDate] <= _end,
        OR ( ISBLANK ( Employees[TerminationDate] ), Employees[TerminationDate] > _end )
    )

Turnover Rate =
DIVIDE ( [Terminations], [Average Headcount] )
```

| Check (FY2024-25) | Expected |
|---|---:|
| Headcount at 31 Mar 2025 | 1,039 |
| Turnover rate | 15.89% |
| Voluntary turnover rate | 12.85% |

## Also included

- **[Power BI theme](theme/hr-dashboard-theme.json):** a calm, accessible colour theme with good/neutral/bad colours for KPI cards. Import with **View → Themes → Browse for themes**.
- **[`measures.dax`](measures.dax):** every measure in one file, generated from the recipes.
- **Indian conventions:** an April-March `FiscalYear` column and FYTD measures, rupee amounts, Indian cities and departments.

## Regenerate the data

```bash
pip install -r requirements.txt
python generate.py
```

The generator is seeded, so the data and expected values are identical on every run. Change the seed or the parameters at the top to create a different company, and the expected values update with it.

## For instructors

Use the expected values as an answer key: students build the model and measures themselves, then check each card. The common wrong answers (counting hires as headcount, averaging monthly turnover, using the end headcount as the denominator) each give a recognisably different number, which makes for a good discussion.

The theory behind the metrics is in the free textbooks [HR Metrics and Analytics](https://hr-metrics-and-analytics.yuvijen.com/), [HR Metrics and Dashboards](https://hr-metrics-and-dashboards.yuvijen.com/) and [Data Visualisation using Power BI](https://data-visualization-using-power-bi.yuvijen.com/).

## Related

- [people-analytics-projects](https://github.com/vijayphd/people-analytics-projects): attrition prediction, pay-equity audit and more in Python
- [analytics-labs](https://github.com/vijayphd/analytics-labs): 26 analytics labs in Python and R
- [teaching-datasets](https://github.com/vijayphd/teaching-datasets): more synthetic datasets

## License

Code and DAX are [MIT](LICENSE). The data is [CC BY 4.0](LICENSE-DATA). All people, departments and figures are synthetic.

---

<sub>Made by [Dr. Vijayakumar P](https://vijayphd.com) · Ph.D. (Management), MBA, UGC JRF · Microsoft Certified: Power BI Data Analyst Associate · free open textbooks at [yuvijen.com](https://yuvijen.com) · [YouTube](https://www.youtube.com/@profvijayphd) · [LinkedIn](https://www.linkedin.com/in/vijaymbaphd)</sub>
