"""Generate the HR star schema used by the cookbook, and the expected value of every measure.

    python generate.py

Writes data/*.csv and expected-values.md. The expected values are computed here in pandas,
independently of DAX, using the same definitions as the recipes, so you can check that your
Power BI measures return the right numbers. Synthetic data, seed 2026.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 2026
START, END = pd.Timestamp("2022-01-01"), pd.Timestamp("2025-12-31")
OUT = Path(__file__).parent / "data"
DEPTS = pd.DataFrame({
    "Department": ["Sales", "Operations", "Technology", "Finance", "HR", "Customer Support"],
    "BudgetedHeadcount": [260, 290, 240, 80, 50, 210],
    "HeadOfDepartment": ["Arun Kumar", "Meena Raj", "Farhan Ali", "Lakshmi Iyer", "Joseph Mathew", "Divya Nair"],
})
PAY_BANDS = pd.DataFrame({"JobLevel": [1, 2, 3, 4, 5],
                          "BandMin": [300_000, 550_000, 950_000, 1_700_000, 3_000_000],
                          "BandMid": [400_000, 720_000, 1_250_000, 2_200_000, 3_900_000],
                          "BandMax": [500_000, 900_000, 1_550_000, 2_700_000, 4_800_000]})
LOCATIONS = ["Chennai", "Bengaluru", "Coimbatore", "Hyderabad", "Pune"]


def employees(rng):
    """Initial workforce on 1 Jan 2022 plus monthly hiring; exits from a monthly hazard."""
    rows, next_id = [], 1
    w = DEPTS.BudgetedHeadcount / DEPTS.BudgetedHeadcount.sum()

    def new(hire_date, tenure_years=0.0):
        nonlocal next_id
        dept = rng.choice(DEPTS.Department, p=w)
        level = int(rng.choice([1, 2, 3, 4, 5], p=[0.42, 0.32, 0.17, 0.07, 0.02]))
        gender = rng.choice(["Female", "Male"], p=[0.43 - 0.05 * (level - 1), 0.57 + 0.05 * (level - 1)])
        age_at_hire = int(np.clip(rng.normal(24 + 4.5 * level, 3), 21, 55))
        band = PAY_BANDS.set_index("JobLevel").loc[level]
        pos = np.clip(rng.normal(0.5 + 0.03 * tenure_years - 0.04 * (gender == "Female"), 0.18), 0, 1)
        salary = round((band.BandMin + pos * (band.BandMax - band.BandMin)) / 1000) * 1000
        rows.append({"EmployeeID": f"E{next_id:05d}", "Gender": gender, "Department": dept, "JobLevel": level,
                     "Location": rng.choice(LOCATIONS), "HireDate": hire_date,
                     "BirthDate": hire_date - pd.Timedelta(days=int(age_at_hire * 365.25 + rng.integers(0, 365))),
                     "AnnualSalary": int(salary), "PerformanceRating": int(rng.choice([1, 2, 3, 4, 5], p=[0.04, 0.12, 0.5, 0.26, 0.08]))})
        next_id += 1

    for _ in range(900):                              # workforce already in place on 1 Jan 2022
        tenure = rng.gamma(1.6, 2.6)
        new(START - pd.Timedelta(days=int(tenure * 365.25) + 1), tenure)
    months = pd.date_range(START, END, freq="MS")
    emp = pd.DataFrame(rows)
    emp["TerminationDate"], emp["TerminationType"] = pd.NaT, None
    for m in months:
        active = emp.HireDate.le(m) & emp.TerminationDate.isna()
        # monthly exit hazard: higher early in tenure, in Sales and Support, at level 1
        tenure_y = (m - emp.HireDate).dt.days / 365.25
        hazard = (0.009 + 0.012 * (tenure_y < 1) + 0.004 * emp.Department.isin(["Sales", "Customer Support"])
                  + 0.003 * (emp.JobLevel == 1) - 0.002 * (emp.PerformanceRating >= 4))
        leave = active & (rng.random(len(emp)) < hazard)
        days_in_month = m.days_in_month
        emp.loc[leave, "TerminationDate"] = [m + pd.Timedelta(days=int(d)) for d in rng.integers(0, days_in_month, leave.sum())]
        emp.loc[leave, "TerminationType"] = np.where(rng.random(leave.sum()) < 0.78, "Voluntary", "Involuntary")
        # hiring replaces leavers and grows the company about 5% a year
        n_hire = int(leave.sum() + rng.poisson(active.sum() * 0.05 / 12))
        rows = []
        for d in rng.integers(0, days_in_month, n_hire):
            new(m + pd.Timedelta(days=int(d)))
        if rows:
            add = pd.DataFrame(rows)
            add["TerminationDate"], add["TerminationType"] = pd.NaT, None
            emp = pd.concat([emp, add], ignore_index=True)
    emp.loc[emp.TerminationDate > END, ["TerminationDate", "TerminationType"]] = [pd.NaT, None]
    return emp


def dates(first):
    d = pd.DataFrame({"Date": pd.date_range(pd.Timestamp(first.year, 1, 1), END, freq="D")})
    d["Year"] = d.Date.dt.year
    d["MonthNo"] = d.Date.dt.month
    d["Month"] = d.Date.dt.strftime("%b")
    d["MonthStart"] = d.Date.dt.to_period("M").dt.start_time
    d["Quarter"] = "Q" + d.Date.dt.quarter.astype(str)
    fy = np.where(d.MonthNo >= 4, d.Year, d.Year - 1)          # Indian financial year, April to March
    d["FiscalYear"] = [f"FY{y}-{str(y + 1)[-2:]}" for y in fy]
    d["IsWorkday"] = d.Date.dt.dayofweek < 5
    return d


def absences(rng, emp, cal):
    workdays = cal.loc[cal.IsWorkday & cal.Date.between(START, END), "Date"].reset_index(drop=True)
    rows, spell = [], 1
    for e in emp.itertuples():
        first = max(e.HireDate, START)
        last = e.TerminationDate if pd.notna(e.TerminationDate) else END
        years = (last - first).days / 365.25
        if years <= 0:
            continue
        for _ in range(rng.poisson(2.2 * years * (1.4 if e.PerformanceRating <= 2 else 1))):
            i = int(np.searchsorted(workdays, first + pd.Timedelta(days=int(rng.integers(0, max(1, (last - first).days))))))
            length = int(rng.choice([1, 1, 1, 2, 2, 3, 5]))
            kind = rng.choice(["Sick", "Casual", "Unplanned"], p=[0.5, 0.35, 0.15])
            for day in workdays[i:i + length]:
                if day <= last:
                    rows.append({"SpellID": f"S{spell:06d}", "EmployeeID": e.EmployeeID, "AbsenceDate": day, "AbsenceType": kind})
            spell += 1
    return pd.DataFrame(rows)


def training(rng, emp):
    courses = {"Data literacy": (8, 6000), "Leadership essentials": (16, 18000), "POSH awareness": (2, 0),
               "Customer excellence": (6, 4000), "Excel for analysis": (10, 5000), "Product certification": (24, 22000)}
    names = list(courses)
    rows = []
    for e in emp.itertuples():
        first = max(e.HireDate, START)
        last = e.TerminationDate if pd.notna(e.TerminationDate) else END
        span = (last - first).days
        if span <= 0:
            continue
        for _ in range(rng.poisson(1.8 * span / 365.25)):
            c = rng.choice(names)
            rows.append({"EmployeeID": e.EmployeeID, "CourseDate": first + pd.Timedelta(days=int(rng.integers(0, span))),
                         "Course": c, "Hours": courses[c][0], "Cost": courses[c][1]})
    return pd.DataFrame(rows)


def requisitions(rng, emp):
    hired = emp[emp.HireDate >= START].sort_values("HireDate")
    ttf = np.clip(rng.gamma(4, 9, len(hired)), 7, 150).round().astype(int)
    src = rng.choice(["Referral", "Job portal", "LinkedIn", "Campus", "Agency"], len(hired), p=[0.25, 0.3, 0.2, 0.15, 0.1])
    cost = {"Referral": 25_000, "Job portal": 12_000, "LinkedIn": 30_000, "Campus": 15_000, "Agency": 90_000}
    req = pd.DataFrame({"Department": hired.Department.to_numpy(), "OpenDate": hired.HireDate.to_numpy() - pd.to_timedelta(ttf, unit="D"),
                        "FilledDate": hired.HireDate.to_numpy(), "Source": src, "RecruitingCost": [cost[s] for s in src]})
    still_open = pd.DataFrame({"Department": rng.choice(DEPTS.Department, 40), "OpenDate": END - pd.to_timedelta(rng.integers(5, 120, 40), unit="D"),
                               "FilledDate": pd.NaT, "Source": None, "RecruitingCost": 0})
    req = pd.concat([req, still_open], ignore_index=True).sort_values("OpenDate").reset_index(drop=True)
    req.insert(0, "RequisitionID", [f"R{i:05d}" for i in range(1, len(req) + 1)])
    return req


# ----------------------------------------------------------------- expected values (same definitions as the recipes)
def active_at(emp, day):
    return emp[(emp.HireDate <= day) & (emp.TerminationDate.isna() | (emp.TerminationDate > day))]


def expected(emp, cal, absn, trn, req, start, end):
    period = cal[cal.Date.between(start, end)]
    month_ends = period.groupby("MonthStart").Date.max()
    avg_hc = np.mean([len(active_at(emp, d)) for d in month_ends])
    hc_end, hc_start = active_at(emp, end), active_at(emp, start - pd.Timedelta(days=1))
    hires = emp[emp.HireDate.between(start, end)]
    terms = emp[emp.TerminationDate.between(start, end)]
    vol = terms[terms.TerminationType == "Voluntary"]
    early = hires[hires.TerminationDate.notna() & ((hires.TerminationDate - hires.HireDate).dt.days < 365)]
    stayed = hc_start[hc_start.TerminationDate.isna() | (hc_start.TerminationDate > end)]
    fem = hc_end[hc_end.Gender == "Female"]
    med = hc_end.groupby("Gender").AnnualSalary.median()
    mid = PAY_BANDS.set_index("JobLevel").BandMid
    ab = absn[absn.AbsenceDate.between(start, end)]
    tr = trn[trn.CourseDate.between(start, end)]
    filled = req[req.FilledDate.between(start, end)]
    workdays = period.IsWorkday.sum()
    ttm_start = end - pd.DateOffset(months=12) + pd.Timedelta(days=1)
    ttm = cal[cal.Date.between(ttm_start, end)].groupby("MonthStart").Date.max()
    ttm_avg = np.mean([len(active_at(emp, d)) for d in ttm])
    ttm_terms = emp.TerminationDate.between(ttm_start, end).sum()
    open_req = req[(req.OpenDate <= end) & (req.FilledDate.isna() | (req.FilledDate > end))]
    v = {
        "Headcount (at period end)": len(hc_end),
        "Headcount Start": len(hc_start),
        "Average Headcount (month-end)": avg_hc,
        "Hires": len(hires),
        "Terminations": len(terms),
        "Voluntary Terminations": len(vol),
        "Turnover Rate": len(terms) / avg_hc,
        "Voluntary Turnover Rate": len(vol) / avg_hc,
        "Annualised Turnover Rate": len(terms) / avg_hc * 365 / len(period),
        "Rolling 12-Month Turnover": ttm_terms / ttm_avg,
        "Retention Rate": len(stayed) / len(hc_start),
        "First-Year Attrition": len(early) / len(hires),
        "Average Tenure (years)": ((end - hc_end.HireDate).dt.days / 365.25).mean(),
        "Average Age (years)": ((end - hc_end.BirthDate).dt.days / 365.25).mean(),
        "Female Share": len(fem) / len(hc_end),
        "Women in Leadership (level 4-5)": (hc_end[hc_end.JobLevel >= 4].Gender == "Female").mean(),
        "Average Salary": hc_end.AnnualSalary.mean(),
        "Median Salary": hc_end.AnnualSalary.median(),
        "Gender Pay Gap (median)": 1 - med["Female"] / med["Male"],
        "Average Compa-Ratio": (hc_end.AnnualSalary / hc_end.JobLevel.map(mid)).mean(),
        "Vacancy Rate": (DEPTS.BudgetedHeadcount.sum() - len(hc_end)) / DEPTS.BudgetedHeadcount.sum(),
        "Absence Days": len(ab),
        "Absence Rate": len(ab) / (avg_hc * workdays),
        "Training Hours": tr.Hours.sum(),
        "Training Hours per Employee": tr.Hours.sum() / avg_hc,
        "Training Cost per Employee": tr.Cost.sum() / avg_hc,
        "Average Time to Fill (days)": (filled.FilledDate - filled.OpenDate).dt.days.mean(),
        "Cost per Hire": filled.RecruitingCost.sum() / len(filled),
        "Open Requisitions (at period end)": len(open_req),
    }
    return v


def fmt(name, x):
    if any(k in name for k in ["Rate", "Share", "Leadership", "Gap", "Attrition", "Turnover"]):
        return f"{x:.2%}"
    if "Salary" in name or "Cost" in name:
        return f"{x:,.0f}"
    if float(x).is_integer():
        return f"{int(x):,}"
    return f"{x:,.2f}"


def main():
    rng = np.random.default_rng(SEED)
    emp = employees(rng)
    cal = dates(emp.HireDate.min())
    absn, trn, req = absences(rng, emp, cal), training(rng, emp), requisitions(rng, emp)
    OUT.mkdir(exist_ok=True)
    for name, df in {"Employees": emp, "Dates": cal, "Absences": absn, "Training": trn, "Requisitions": req,
                     "Departments": DEPTS, "PayBands": PAY_BANDS}.items():
        df.to_csv(OUT / f"{name}.csv", index=False, date_format="%Y-%m-%d")
    periods = {"FY2024-25 (1 Apr 2024 to 31 Mar 2025)": (pd.Timestamp("2024-04-01"), pd.Timestamp("2025-03-31")),
               "Calendar 2025": (pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-31"))}
    table = pd.DataFrame({p: expected(emp, cal, absn, trn, req, *se) for p, se in periods.items()})
    lines = ["# Expected values", "",
             "Computed in pandas by [`generate.py`](generate.py), independently of DAX, using the definitions in the recipes.",
             "Put a card or table visual in Power BI filtered to each period (for example, a slicer on `Dates[FiscalYear]` or `Dates[Year]`)",
             "with no other filters, and compare. Small differences in the last decimal are rounding.", "",
             "| Measure | " + " | ".join(table.columns) + " |", "|---|" + "---:|" * len(table.columns)]
    for m, row in table.iterrows():
        lines.append(f"| {m} | " + " | ".join(fmt(m, x) for x in row) + " |")
    (Path(__file__).parent / "expected-values.md").write_text("\n".join(lines) + "\n")
    # sanity checks on the generated data
    assert emp.EmployeeID.is_unique and (emp.TerminationDate.isna() | (emp.TerminationDate >= emp.HireDate)).all()
    assert absn.AbsenceDate.dt.dayofweek.lt(5).all()
    print(f"{len(emp):,} employees, {len(absn):,} absence days, {len(trn):,} training records, {len(req):,} requisitions")
    print(table.loc[["Headcount (at period end)", "Turnover Rate", "Voluntary Turnover Rate", "Female Share", "Gender Pay Gap (median)"]])


if __name__ == "__main__":
    main()
