# 00 · The data model

Every recipe assumes this star schema. Build it once and every measure works.

## Load the tables

In Power BI Desktop: **Home → Get data → Text/CSV**, and load each file in [`data/`](../data):

| Table | Grain | Key columns |
|---|---|---|
| `Employees` | one row per person ever employed | `EmployeeID`, `HireDate`, `TerminationDate` (blank if still employed), `TerminationType`, `Gender`, `Department`, `JobLevel`, `AnnualSalary`, `BirthDate` |
| `Dates` | one row per calendar day | `Date`, `Year`, `MonthStart`, `FiscalYear` (April to March), `IsWorkday` |
| `Departments` | one row per department | `Department`, `BudgetedHeadcount` |
| `PayBands` | one row per job level | `JobLevel`, `BandMin`, `BandMid`, `BandMax` |
| `Absences` | one row per employee per absence day | `EmployeeID`, `AbsenceDate`, `SpellID`, `AbsenceType` |
| `Training` | one row per course attended | `EmployeeID`, `CourseDate`, `Hours`, `Cost` |
| `Requisitions` | one row per job opening | `RequisitionID`, `Department`, `OpenDate`, `FilledDate`, `RecruitingCost` |

Check in Power Query that every date column has type **Date** and `IsWorkday` has type **True/False**.

## Mark the date table

Select `Dates`, then **Table tools → Mark as date table**, and choose `Dates[Date]`. Time-intelligence functions such as `TOTALYTD` and `SAMEPERIODLASTYEAR` rely on this.

## Create the relationships

In **Model view**, create these (all one-to-many, single direction, from the first table to the second):

| From (one side) | To (many side) | Active? |
|---|---|---|
| `Dates[Date]` | `Absences[AbsenceDate]` | Active |
| `Dates[Date]` | `Training[CourseDate]` | Active |
| `Dates[Date]` | `Requisitions[FilledDate]` | Active |
| `Dates[Date]` | `Employees[HireDate]` | **Inactive** |
| `Dates[Date]` | `Employees[TerminationDate]` | **Inactive** |
| `Departments[Department]` | `Employees[Department]` | Active |
| `Departments[Department]` | `Requisitions[Department]` | Active |
| `PayBands[JobLevel]` | `Employees[JobLevel]` | Active |
| `Employees[EmployeeID]` | `Absences[EmployeeID]` | Active |
| `Employees[EmployeeID]` | `Training[EmployeeID]` | Active |

**Why are the two `Employees` date relationships inactive?** An employee has two dates that matter (hire and exit), and "who is employed on a date" depends on both at once. So `Employees` is not filtered by `Dates` directly. Headcount measures read the selected dates and filter `Employees` themselves; hire and termination counts switch on the relevant relationship with `USERELATIONSHIP`. This is the standard pattern for HR models.

## Create a measures table

**Home → Enter data**, name the table `_Measures`, load it, and create all measures there. Delete its placeholder column after the first measure is added. Keeping measures in one table makes them easy to find.

## Hide what report users should not use

Hide the key columns on the many side (for example `Absences[EmployeeID]`) and the raw date columns in `Employees`, so slicers and visuals use `Dates` and `Departments` instead.

## Check

With the model built and the measures from [01 · Headcount](01-headcount.md) added, a card showing `[Headcount]` with a `Dates[FiscalYear]` slicer set to FY2024-25 should show **1,039**. See [expected values](../expected-values.md) for every measure.
