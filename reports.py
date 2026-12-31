from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

def make_pdf(project,city,quality,area,result,mat,total,budget):
    buf=BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=14*mm,leftMargin=14*mm,topMargin=14*mm,bottomMargin=14*mm)
    styles=getSampleStyleSheet()
    story=[Paragraph("Ghar Kharcha V2 - Construction Cost Plan",styles["Title"]),
           Paragraph(f"Project: {project} | Reference city: {city} | Quality: {quality}",styles["Normal"]),
           Paragraph(f"Covered area used: {area:,.0f} sq ft",styles["Normal"]),Spacer(1,6*mm),
           Paragraph("Cost summary (PKR)",styles["Heading2"])]
    data=[["Cost component","Amount (PKR)"],["Materials",f"{result['material_cost']:,.0f}"],
          ["Structure labour",f"{result['structure_labour']:,.0f}"],["Basement allowance",f"{result['basement_cost']:,.0f}"],
          ["Grey structure",f"{result['grey_total']:,.0f}"],["Finishing",f"{result['finishing_total']:,.0f}"],
          ["Contingency",f"{result['safety']:,.0f}"],["Total incl. extras",f"{total:,.0f}"],
          ["Available budget",f"{budget:,.0f}" if budget else "Not entered"]]
    t=Table(data,colWidths=[95*mm,60*mm])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dcebe4")),("GRID",(0,0),(-1,-1),.4,colors.grey),("PADDING",(0,0),(-1,-1),5)]))
    story += [t,Spacer(1,6*mm),Paragraph("Material schedule",styles["Heading2"])]
    tab=[list(mat.columns)]+mat.fillna("").astype(str).values.tolist()
    mt=Table(tab,repeatRows=1,colWidths=[48*mm,25*mm,20*mm,30*mm,38*mm])
    mt.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dcebe4")),("GRID",(0,0),(-1,-1),.3,colors.grey),("FONTSIZE",(0,0),(-1,-1),7),("PADDING",(0,0),(-1,-1),4)]))
    story += [mt,Spacer(1,7*mm),Paragraph("Important engineering limitation",styles["Heading2"]),
              Paragraph("This planning estimate uses published estimator quantity assumptions and user-selected reference rates. It is not a measured BOQ, structural design, foundation recommendation, tender document or procurement schedule. A qualified engineer must verify drawings, site conditions, soil, loads, reinforcement, code compliance and quantities. Verify local supplier prices before relying on this estimate.",styles["BodyText"])]
    doc.build(story)
    return buf.getvalue()
