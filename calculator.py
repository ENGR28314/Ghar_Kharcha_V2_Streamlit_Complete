import pandas as pd

QUALITY={"Economy":0.88,"Standard":1.0,"Premium":1.15,"Luxury":1.35}
DESIGN={"Efficient / simple layout":(0.98,0.95),"Typical layout":(1.0,1.0),"Architecturally complex":(1.06,1.15)}
CITY_FACTOR={"Lahore":1.0,"Islamabad":1.08,"Rawalpindi":0.95,"Faisalabad":0.90,"Multan":0.88,"Peshawar":0.87,"Gujranwala":0.89,"Sialkot":0.90,"Sargodha":0.87}
FINISH={"Economy":900,"Standard":1450,"Premium":2300,"Luxury":3300}
TURNKEY={"Economy":280,"Standard":480,"Premium":900,"Luxury":1500}

def calculate_project(x):
    area=float(x["covered_area"]); basement=float(x["basement_area"])
    quality=x["quality"]; qf=QUALITY[quality]
    design_mat,design_lab=DESIGN[x["design"]]
    # Published estimator quantity assumptions; transparent screening, not structural design.
    qty_factor=qf*design_mat
    quantities={
        "Cement (50 kg bags)":area*0.42*qty_factor,
        "Steel (kg)":area*3.6*qty_factor,
        "Bricks (nos.)":area*27*qty_factor,
        "Sand (cft)":area*1.1*qty_factor,
        "Crush (cft)":area*0.85*qty_factor,
    }
    rates=x["material_rates"]
    material_cost=(quantities["Cement (50 kg bags)"]*float(rates["cement_pkr_bag"])
        + quantities["Bricks (nos.)"]/1000*float(rates["bricks_pkr_1000"])
        + quantities["Sand (cft)"]*float(rates["sand_pkr_cft"])
        + quantities["Crush (cft)"]*float(rates["crush_pkr_cft"])
        + quantities["Steel (kg)"]*265)
    city=x["city"]
    city_factor=CITY_FACTOR.get(city,1.0)
    storey_factor=1+0.03*max(0,int(x.get("storeys",1))-1) # Published methodology allowance: +3% per extra storey.
    structure_labour=area*float(rates["grey_labour_pkr_sqft"])*city_factor*storey_factor*design_lab
    # Basement is a separate allowance; methodology reference uses +45% of above-grade grey rate.
    basement_cost=basement*((material_cost/area if area else 0)*0.65 + (float(rates["grey_labour_pkr_sqft"])*design_lab)*0.35)*1.45
    grey_total=material_cost+structure_labour+basement_cost
    finish_area=area+basement
    finishing_total=finish_area*FINISH[quality]*city_factor*design_lab
    subtotal=grey_total+finishing_total
    safety=subtotal*float(x["contingency_pct"])/100
    grand=subtotal+safety
    return {"quantities":quantities,"material_cost":material_cost,"structure_labour":structure_labour,
            "basement_cost":basement_cost,"grey_total":grey_total,"finishing_total":finishing_total,
            "subtotal":subtotal,"safety":safety,"grand_total":grand,"quality_factor":qf,
            "design_material_factor":design_mat,"design_labour_factor":design_lab,"city_factor":city_factor}

def material_cost_table(result,rates):
    q=result["quantities"]
    rows=[
        ("Cement",q["Cement (50 kg bags)"],"bag",rates["cement_pkr_bag"]),
        ("Steel Grade 60",q["Steel (kg)"],"kg",265),
        ("Bricks",q["Bricks (nos.)"],"number",None),
        ("Sand",q["Sand (cft)"],"cft",rates["sand_pkr_cft"]),
        ("Crush",q["Crush (cft)"],"cft",rates["crush_pkr_cft"]),
    ]
    output=[]
    for name,qty,unit,rate in rows:
        if name=="Bricks":
            rate=float(rates["bricks_pkr_1000"])/1000
            unit="number"
        amount=qty*float(rate)
        output.append({"Material":name,"Quantity":round(qty,2),"Unit":unit,"Rate (PKR)":round(float(rate),2),"Amount (PKR)":round(amount,2)})
    output.extend([
        {"Material":"Structure labour allowance","Quantity":"","Unit":"","Rate (PKR)":"","Amount (PKR)":round(result["structure_labour"],2)},
        {"Material":"Basement allowance","Quantity":"","Unit":"","Rate (PKR)":"","Amount (PKR)":round(result["basement_cost"],2)},
        {"Material":"Grey structure subtotal","Quantity":"","Unit":"","Rate (PKR)":"","Amount (PKR)":round(result["grey_total"],2)},
        {"Material":"Finishing allowance","Quantity":"","Unit":"","Rate (PKR)":"","Amount (PKR)":round(result["finishing_total"],2)},
        {"Material":"Contingency","Quantity":"","Unit":"","Rate (PKR)":"","Amount (PKR)":round(result["safety"],2)},
        {"Material":"ESTIMATED TOTAL","Quantity":"","Unit":"","Rate (PKR)":"","Amount (PKR)":round(result["grand_total"],2)},
    ])
    return pd.DataFrame(output)
