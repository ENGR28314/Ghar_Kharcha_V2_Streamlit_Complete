import pandas as pd

def calculate_payroll(workers, minimum_monthly, overtime_multiplier):
    rows=[]
    gross=deductions=0.0
    below=False
    for _,r in workers.iterrows():
        wage=max(0,float(r.get("Daily / monthly wage",0) or 0))
        days=max(0,float(r.get("Days worked",0) or 0))
        ot=max(0,float(r.get("Overtime hours",0) or 0))
        deduction=max(0,float(r.get("Advances / deductions",0) or 0))
        pay_type=r.get("Pay type","Daily")
        if pay_type=="Monthly":
            base=wage*min(days,26)/26
            daily_equiv=wage/26
            hourly=daily_equiv/8
        else:
            base=wage*days
            daily_equiv=wage
            hourly=wage/8
        overtime=ot*hourly*float(overtime_multiplier)
        net=max(0,base+overtime-deduction)
        min_daily=float(minimum_monthly)/26
        is_below=(daily_equiv+1e-6<min_daily)
        below=below or is_below
        gross+=base+overtime
        deductions+=deduction
        rows.append({"Worker / trade":r.get("Worker / trade","Worker"),"Base wages (PKR)":base,
                     "Overtime (PKR)":overtime,"Deductions (PKR)":deduction,
                     "Net pay (PKR)":net,"Daily equivalent (PKR)":daily_equiv,
                     "Below unskilled minimum reference":is_below})
    return {"gross":gross,"deductions":deductions,"net":gross-deductions,
            "below_minimum":below,"detail":pd.DataFrame(rows)}
