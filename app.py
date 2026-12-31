from __future__ import annotations
from datetime import date
from io import BytesIO
import pandas as pd
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from calculator import calculate_project, material_cost_table, finishing_breakdown
from labour import calculate_payroll

st.set_page_config(page_title="Ghar Kharcha V2", page_icon="🏠", layout="wide")
st.markdown("""
<style>
.main .block-container{max-width:1500px;padding-top:1.2rem}
.hero{padding:1.3rem 1.5rem;border-radius:16px;background:linear-gradient(120deg,#e8f3ed,#edf3fb)}
.hero h1{color:#173f33;margin:0}.hero p{margin:.35rem 0 0;color:#42564e}
div[data-testid="stMetric"]{background:#f7f9fc;padding:12px;border-radius:12px;border:1px solid #e7ebf0}
</style>
""",unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🏠 Ghar Kharcha V2</h1><p>Engineering-led house cost planning • Punjab MRS • City material rates • Labour wages • BOQ and budget management</p></div>',unsafe_allow_html=True)
st.caption("Pakistan • PKR • Reference rates are dated datasets, not guaranteed live quotations. Confirm all prices and engineering quantities before procurement or construction.")

DATA= "data"
mrs=pd.read_csv(f"{DATA}/punjab_mrs_2nd_biannual_2026.csv")
wages=pd.read_csv(f"{DATA}/city_labour_wages_nov_2026.csv")
cityrates=pd.read_csv(f"{DATA}/city_material_planning_rates.csv")

with st.sidebar:
    st.header("Project configuration")
    project=st.text_input("Project name","My House")
    city=st.selectbox("Reference city",["Lahore","Rawalpindi","Faisalabad","Multan","Gujranwala","Sargodha","Islamabad","Peshawar","Other / manual"])
    quality=st.selectbox("Construction quality",["Economy","Standard","Premium","Luxury"],index=1)
    storeys=st.number_input("Number of storeys",1,5,1)
    plot_area=st.number_input("Plot area (sq ft)",min_value=0.0,value=2250.0,step=50.0)
    ground_coverage=st.slider("Ground coverage (%)",30,95,75)
    covered_area_manual=st.number_input("Override total covered area (sq ft; 0 = calculate)",min_value=0.0,value=0.0,step=50.0)
    basement_area=st.number_input("Basement covered area (sq ft)",min_value=0.0,value=0.0,step=25.0)
    design=st.selectbox("Design complexity",["Efficient / simple layout","Typical layout","Architecturally complex"],index=1)
    contingency=st.number_input("Contingency (%)",0.0,30.0,10.0,1.0)
    budget=st.number_input("Available budget (PKR)",min_value=0.0,value=0.0,step=100000.0)

tabs=st.tabs(["🏡 Project & Estimate","🧱 Materials & Rates","🏛️ Punjab MRS","👷 Labour & Payroll","🪟 Finishing & Extras","📋 BOQ & Reports","📚 Methodology & Sources"])

# Load city reference values. Unknown city must be manually quoted; never infer city factor.
selected_city = city if city!="Other / manual" else "Sargodha"
city_row=cityrates[cityrates.city==selected_city]
if city_row.empty: city_row=cityrates[cityrates.city=="Sargodha"]
cr=city_row.iloc[0]
area = covered_area_manual if covered_area_manual>0 else plot_area*ground_coverage/100*storeys
area = max(0,area)
inputs={"covered_area":area,"basement_area":basement_area,"quality":quality,"design":design,"storeys":int(storeys),
        "city":city,"contingency_pct":contingency,"material_rates":cr.to_dict()}
result=calculate_project(inputs)
with tabs[0]:
    st.subheader("House area and cost overview")
    x1,x2,x3,x4=st.columns(4)
    x1.metric("Estimated covered area",f"{area:,.0f} sq ft")
    x2.metric("Grey structure",f"PKR {result['grey_total']:,.0f}")
    x3.metric("Finishing allowance",f"PKR {result['finishing_total']:,.0f}")
    x4.metric("Project estimate",f"PKR {result['grand_total']:,.0f}")
    st.info("Area estimate = plot area × ground coverage × storeys unless an override is entered. Basement is separately included. Verify actual covered area from approved architectural drawings.")
    st.markdown("### Material quantity screening")
    st.dataframe(pd.DataFrame(result["quantities"].items(),columns=["Material","Indicative quantity"]),use_container_width=True,hide_index=True)
    st.markdown("### Budget position")
    if budget>0:
        gap=max(0,result["grand_total"]-budget)
        st.metric("Budget shortfall",f"PKR {gap:,.0f}" if gap else "Within budget",
                  delta=f"{(budget-result['grand_total']):,.0f} PKR remaining" if gap==0 else None)
        st.progress(min(1.0,budget/result["grand_total"]) if result["grand_total"] else 0)
    else:
        st.caption("Enter an available budget in the sidebar to calculate the budget gap.")

with tabs[1]:
    st.subheader("City-wise material reference rates")
    st.write("Reference values reproduced from ConstructionCostPK methodology page. They are planning references; obtain dated delivered quotations from local suppliers.")
    st.dataframe(cityrates,use_container_width=True,hide_index=True)
    st.markdown("### Selected city rate card")
    st.dataframe(pd.DataFrame([
        ["Cement (50 kg bag)",cr["cement_pkr_bag"],"bag"],
        ["Bricks (A-class)",cr["bricks_pkr_1000"],"1000 bricks"],
        ["Sand",cr["sand_pkr_cft"],"cft"],
        ["Crush",cr["crush_pkr_cft"],"cft"],
    ],columns=["Material","Reference rate (PKR)","Unit"]),use_container_width=True,hide_index=True)
    st.warning("City rates are not a supplier quote. For Bhalwal or any unlisted town, use the nearest published city only as a comparison and enter a local quotation before relying on the estimate.")
    st.download_button("Download city material rate register",cityrates.to_csv(index=False).encode(), "city_material_rates.csv","text/csv")

with tabs[2]:
    st.subheader("Punjab Market Rates System (MRS)")
    st.caption("Source period: 2nd Bi-Annual 2026 (01 July–31 December 2026). This is a dated schedule and should be replaced when the next official schedule is published.")
    mrs_city=st.selectbox("MRS district",["Lahore","Rawalpindi","Faisalabad","Multan","Gujranwala"])
    mrs_view=mrs[["work_item","mrs_item","unit","labour_rate_pkr",f"{mrs_city}_composite_pkr","schedule"]].rename(columns={f"{mrs_city}_composite_pkr":"composite_rate_pkr"})
    st.dataframe(mrs_view,use_container_width=True,hide_index=True)
    st.markdown("### Apply a published MRS item")
    chosen=st.selectbox("Work item",mrs["work_item"].tolist())
    qty=st.number_input("Quantity in the unit shown",min_value=0.0,value=0.0,step=1.0)
    mode=st.radio("Rate basis",["Composite (materials + work where published)","Labour only"],horizontal=True)
    row=mrs[mrs.work_item==chosen].iloc[0]
    rate=row[f"{mrs_city}_composite_pkr"] if mode.startswith("Composite") else row["labour_rate_pkr"]
    if pd.isna(rate):
        st.warning("No composite rate is printed for this item. Select Labour only or another item.")
    else:
        divisor=1000 if row["unit"]=="1000 Cft" else 100 if row["unit"] in ["100 Cft","100 Sft"] else 1
        total=qty*float(rate)
        st.metric("Calculated amount (PKR)",f"{total:,.2f}")
        st.caption(f"Rate: PKR {rate:,.2f} per {row['unit']}. Quantity multiplication is performed by Ghar Kharcha.")
    st.download_button("Download Punjab MRS register",mrs.to_csv(index=False).encode(),"punjab_mrs_2nd_biannual_2026.csv","text/csv")
    st.caption("MRS units are not interchangeable. Check item descriptions and inclusions. Some RCC schedule items exclude reinforcement steel.")

with tabs[3]:
    st.subheader("Trade-wise wages and payroll calculator")
    wage_city=st.selectbox("Wage survey city",wages.city.tolist(),index=wages.city.tolist().index("Sargodha"))
    wr=wages[wages.city==wage_city].iloc[0]
    st.caption(f"Published city wage reference: {wr['rate_period']}.")
    wage_reference=pd.DataFrame([
        ["Mason",wr.mason_pkr_day,"per day"],["Unskilled labourer",wr.unskilled_labourer_pkr_day,"per day"],
        ["Painter",wr.painter_pkr_day,"per day"],["Plumber",wr.plumber_pkr_day,"per day"],
        ["Electrician",wr.electrician_pkr_per_point,"per point wired"],
    ],columns=["Trade","Reference rate (PKR)","Unit"])
    st.dataframe(wage_reference,use_container_width=True,hide_index=True)
    st.markdown("### Worker payroll")
    default_workers=pd.DataFrame([
        {"Worker / trade":"Mason","Pay type":"Daily","Daily / monthly wage":float(wr.mason_pkr_day),"Days worked":26,"Overtime hours":0.0,"Advances / deductions":0.0},
        {"Worker / trade":"Steel fixer","Pay type":"Daily","Daily / monthly wage":2200.0,"Days worked":26,"Overtime hours":0.0,"Advances / deductions":0.0},
        {"Worker / trade":"Labourer","Pay type":"Daily","Daily / monthly wage":float(wr.unskilled_labourer_pkr_day),"Days worked":26,"Overtime hours":0.0,"Advances / deductions":0.0},
        {"Worker / trade":"Painter","Pay type":"Daily","Daily / monthly wage":float(wr.painter_pkr_day),"Days worked":10,"Overtime hours":0.0,"Advances / deductions":0.0},
    ])
    workers=st.data_editor(default_workers,num_rows="dynamic",use_container_width=True,
        column_config={"Pay type":st.column_config.SelectboxColumn(options=["Daily","Monthly"]),
                       "Daily / monthly wage":st.column_config.NumberColumn(min_value=0.0),
                       "Days worked":st.column_config.NumberColumn(min_value=0.0),
                       "Overtime hours":st.column_config.NumberColumn(min_value=0.0),
                       "Advances / deductions":st.column_config.NumberColumn(min_value=0.0)})
    province=st.selectbox("Minimum wage reference",["Punjab","Sindh","Khyber Pakhtunkhwa","Balochistan","Islamabad"])
    min_month={"Punjab":40000,"Sindh":43000,"Khyber Pakhtunkhwa":40000,"Balochistan":37000,"Islamabad":40700}[province]
    monthly_override=st.number_input("Override monthly minimum wage (PKR)",min_value=0.0,value=float(min_month),step=500.0)
    overtime_multiplier=st.number_input("Overtime multiplier",1.0,3.0,2.0,0.25)
    payroll=calculate_payroll(workers,monthly_override,overtime_multiplier)
    p1,p2,p3=st.columns(3)
    p1.metric("Gross wages + overtime",f"PKR {payroll['gross']:,.0f}")
    p2.metric("Advances / deductions",f"PKR {payroll['deductions']:,.0f}")
    p3.metric("Net payroll",f"PKR {payroll['net']:,.0f}")
    st.dataframe(payroll["detail"],use_container_width=True,hide_index=True)
    if payroll["below_minimum"]:
        st.warning("One or more daily-equivalent wages are below the selected unskilled minimum-wage reference. Confirm the latest applicable notification and skilled-trade rules with the relevant Labour Department.")
    else:
        st.success("No worker is below the selected unskilled minimum-wage comparison based on the entered data.")
    st.caption("The reference page notes that minimum wage notifications differ by province and date; some figures are not confirmed as current notifications. This tool is a screening aid, not a legal determination. Overtime and payroll treatment must be checked against applicable law.")

with tabs[4]:
    st.subheader("Finishing, turnkey and optional extras")
    finish_rate={"Economy":900,"Standard":1450,"Premium":2300,"Luxury":3300}[quality]
    labour_share={"Economy":.42,"Standard":.45,"Premium":.47,"Luxury":.50}[quality]
    turnkey_rate={"Economy":280,"Standard":480,"Premium":900,"Luxury":1500}[quality]
    extra_baths=st.number_input("Extra bathrooms beyond base allowance",0,20,0)
    extra_kitchens=st.number_input("Extra kitchens beyond one",0,10,0)
    boundary_length=st.number_input("Boundary wall length (running ft)",0.0,5000.0,0.0)
    include_turnkey=st.checkbox("Include turnkey fit-out allowance",False)
    extras_bath={"Economy":70000,"Standard":110000,"Premium":180000,"Luxury":280000}[quality]
    extras_kitchen={"Economy":125000,"Standard":190000,"Premium":325000,"Luxury":550000}[quality]
    boundary_rate={"Economy":2400,"Standard":3200,"Premium":4200,"Luxury":5600}[quality]
    turn_cost=area*turnkey_rate if include_turnkey else 0
    extra_cost=extra_baths*extras_bath+extra_kitchens*extras_kitchen+boundary_length*boundary_rate+turn_cost
    st.metric("Finishing rate reference",f"PKR {finish_rate:,.0f} / sq ft")
    st.write(f"Finishing material share: {100-labour_share*100:.0f}% • labour share: {labour_share*100:.0f}%")
    st.metric("Optional extras total",f"PKR {extra_cost:,.0f}")
    st.dataframe(pd.DataFrame([
        ["Extra bathrooms",extra_baths,extras_bath,extra_baths*extras_bath],
        ["Extra kitchens",extra_kitchens,extras_kitchen,extra_kitchens*extras_kitchen],
        ["Boundary wall",boundary_length,boundary_rate,boundary_length*boundary_rate],
        ["Turnkey fit-out",area if include_turnkey else 0,turnkey_rate,turn_cost],
    ],columns=["Item","Quantity","Reference rate","Amount (PKR)"]),use_container_width=True,hide_index=True)
    st.caption("Quality rates and extras are reference assumptions from ConstructionCostPK methodology; adjust them using current local quotations and scope specifications.")

with tabs[5]:
    st.subheader("Project BOQ and downloadable reports")
    mat=material_cost_table(result,cr)
    st.markdown("### Material cost schedule")
    st.dataframe(mat,use_container_width=True,hide_index=True)
    total_with_extras=result["grand_total"]+extra_cost
    st.metric("Total including optional extras",f"PKR {total_with_extras:,.0f}")
    csv=mat.to_csv(index=False).encode()
    st.download_button("Download material BOQ CSV",csv,"Ghar_Kharcha_V2_Material_BOQ.csv","text/csv")
    mrs_csv=mrs.to_csv(index=False).encode()
    wage_csv=wages.to_csv(index=False).encode()
    st.download_button("Download all reference rates (MRS CSV)",mrs_csv,"Punjab_MRS_2026.csv","text/csv")
    st.download_button("Download wage dataset CSV",wage_csv,"City_Labour_Wages_2026.csv","text/csv")
    if st.button("Generate project PDF report",type="primary"):
        pdf=make_pdf(project,city,quality,area,result,mat,total_with_extras,budget)
        st.download_button("Download Ghar Kharcha V2 PDF",pdf,"Ghar_Kharcha_V2_Report.pdf","application/pdf")
with tabs[6]:
    st.subheader("Calculation methodology and source register")
    st.markdown("#### Grey structure screening quantities (standard reference)")
    st.write("Standard reference quantities per covered sq ft: cement 0.42 bags (50 kg), steel 3.6 kg, bricks 27 nos., sand 1.1 cft and crush 0.85 cft. Economy/standard/premium/luxury quantity factors: 0.88 / 1.00 / 1.15 / 1.35. These are published estimator assumptions, not structural design or a measured BOQ.")
    st.markdown("#### Methodology factors")
    st.write("The published reference methodology applies a 3% allowance per additional storey to structure labour, and city/design factors to relevant labour allowances. The supplied city reference labour rates are used as the baseline. User-entered quotations should be treated as exact values rather than silently adjusted. Finishing is shown separately from grey structure.")
    st.markdown("#### Source links")
    st.markdown("- [Patwari.pk – Punjab MRS rates](https://patwari.pk/tools/construction-rates-punjab)")
    st.markdown("- [SmartConstruction.pk – Labour wage calculator](https://smartconstruction.pk/calculators/labour-wage)")
    st.markdown("- [ConstructionCostPK – Methodology](https://constructioncostpk.com/methodology/)")
    st.markdown("- [Punjab Finance Department – MRS](https://finance.punjab.gov.pk/)")
    st.markdown("- [Pakistan Bureau of Statistics](https://www.pbs.gov.pk/)")
    st.warning("The Punjab MRS register in this release is the 2nd Bi-Annual 2026 period ending 31 December 2026. Refresh it when a new official schedule is published. Market and wage surveys are not legal notifications or supplier quotations.")
    st.error("Engineering disclaimer: No structural design is performed. Foundations, reinforcement schedules, member sizing, soil bearing capacity, seismic detailing, load paths and code compliance require approved drawings, site investigation and review by a qualified engineer.")

st.divider()
st.caption("Ghar Kharcha V2 • Data provenance is shown alongside reference rates • Verify local prices and all engineering quantities.")
