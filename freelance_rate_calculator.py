#!/usr/bin/env python3
"""
Freelance Rate Calculator for Simone Morciano
Calculates equivalent daily rates for freelance work based on current employment terms
"""

import math
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

class FreelanceRateCalculator:
    def __init__(self):
        # Current employment terms
        self.current_annual_salary = 28000
        self.expected_rise = 0.10  # 10% rise
        self.adjusted_salary = self.current_annual_salary * (1 + self.expected_rise)
        
        self.weekly_hours = 26.25
        self.basic_rate = 20.51
        self.annual_leave_days = 12.5
        self.monthly_net_pay = 1973.50
        
        # Freelance working pattern
        self.freelance_days_per_week = 3.5
        self.hours_per_day = 7.5
        self.freelance_hours_per_week = self.freelance_days_per_week * self.hours_per_day
        
        # Tax rates for 2024/25 (assuming current tax year)
        self.personal_allowance = 12570  # £12,570 for 2024/25
        self.basic_rate_threshold = 50270  # £37,700 above personal allowance
        self.basic_tax_rate = 0.20
        self.higher_tax_rate = 0.40
        self.ni_threshold = 12570  # National Insurance threshold
        self.ni_rate_employee = 0.12  # Employee NI rate
        self.ni_rate_self_employed = 0.09  # Self-employed NI rate (Class 4)
        
        # Working days calculation
        self.working_days_per_year = 260  # Standard working days
        self.freelance_days_per_year = self.freelance_days_per_week * 52
        
    def calculate_current_position(self):
        """Calculate details of current employment position"""
        annual_gross = self.adjusted_salary
        
        # Calculate adjusted net pay based on 10% gross increase
        # Assuming the net pay scales proportionally with gross (simplified estimate)
        original_annual_net = self.monthly_net_pay * 12
        adjusted_annual_net = original_annual_net * (1 + self.expected_rise)
        
        # Current hourly rate based on adjusted salary
        total_hours_per_year = self.weekly_hours * 52
        effective_hourly_rate = annual_gross / total_hours_per_year
        
        # Calculate actual working days (excluding annual leave)
        # Standard working days per year minus annual leave
        actual_working_days_per_year = self.working_days_per_year - self.annual_leave_days
        
        # Calculate current day rate based on actual working days
        current_day_rate = annual_gross / actual_working_days_per_year
        
        return {
            'annual_gross': annual_gross,
            'annual_net_estimate': adjusted_annual_net,
            'original_annual_net': original_annual_net,
            'total_hours_per_year': total_hours_per_year,
            'effective_hourly_rate': effective_hourly_rate,
            'actual_working_days_per_year': actual_working_days_per_year,
            'current_day_rate': current_day_rate
        }
    
    def calculate_tax_and_ni(self, annual_income, use_personal_allowance=True):
        """Calculate income tax and National Insurance"""
        if use_personal_allowance:
            taxable_income = max(0, annual_income - self.personal_allowance)
        else:
            taxable_income = annual_income
        
        # Income tax
        if taxable_income <= (self.basic_rate_threshold - self.personal_allowance):
            income_tax = taxable_income * self.basic_tax_rate
        else:
            basic_tax = (self.basic_rate_threshold - self.personal_allowance) * self.basic_tax_rate
            higher_tax = (taxable_income - (self.basic_rate_threshold - self.personal_allowance)) * self.higher_tax_rate
            income_tax = basic_tax + higher_tax
        
        # National Insurance (Class 4 for self-employed)
        ni_liable_income = max(0, annual_income - self.ni_threshold)
        national_insurance = ni_liable_income * self.ni_rate_self_employed
        
        return income_tax, national_insurance
    
    def calculate_freelance_scenarios(self):
        """Calculate freelance rates for different scenarios"""
        current_pos = self.calculate_current_position()
        
        # Use the actual day rate (excluding holidays) as the baseline for freelance rate
        baseline_day_rate = current_pos['current_day_rate']
        
        # Add 15% markup for freelance expenses, uncertainty, sick leave, etc.
        markup_percentage = 0.15
        recommended_day_rate = baseline_day_rate * (1 + markup_percentage)
        recommended_hourly_rate = recommended_day_rate / self.hours_per_day
        
        # Calculate annual gross needed for this day rate
        annual_gross_needed = recommended_day_rate * self.freelance_days_per_year
        
        scenarios = {}
        
        # Scenario 1: With personal allowance
        scenarios['with_allowance'] = self._calculate_scenario_from_day_rate(
            recommended_day_rate, recommended_hourly_rate, annual_gross_needed, 
            baseline_day_rate, True, "With Personal Allowance"
        )
        
        # Scenario 2: Without personal allowance
        scenarios['without_allowance'] = self._calculate_scenario_from_day_rate(
            recommended_day_rate, recommended_hourly_rate, annual_gross_needed,
            baseline_day_rate, False, "Without Personal Allowance"
        )
        
        return current_pos, scenarios
    
    def _calculate_scenario_from_day_rate(self, day_rate, hourly_rate, annual_gross, baseline_day_rate, use_allowance, scenario_name):
        """Calculate scenario based on day rate approach"""
        # Calculate tax and NI on the annual gross
        tax, ni = self.calculate_tax_and_ni(annual_gross, use_allowance)
        net_annual = annual_gross - tax - ni
        
        markup_percentage = 0.15  # 15% markup
        
        return {
            'scenario_name': scenario_name,
            'gross_annual': annual_gross,
            'tax': tax,
            'ni': ni,
            'net_annual': net_annual,
            'daily_rate': baseline_day_rate,
            'hourly_rate': baseline_day_rate / self.hours_per_day,
            'daily_rate_with_markup': day_rate,
            'hourly_rate_with_markup': hourly_rate,
            'use_allowance': use_allowance,
            'markup_percentage': markup_percentage * 100
        }
    
    def _calculate_scenario(self, target_net, use_allowance, scenario_name):
        """Calculate required daily rate for a scenario"""
        # Iteratively find the gross income needed to achieve target net
        gross_income = target_net * 1.4  # Starting estimate
        
        for _ in range(20):  # Max iterations
            tax, ni = self.calculate_tax_and_ni(gross_income, use_allowance)
            net_income = gross_income - tax - ni
            
            if abs(net_income - target_net) < 100:  # Within £100
                break
                
            # Adjust gross income
            ratio = target_net / net_income if net_income > 0 else 1.2
            gross_income *= ratio
        
        # Calculate daily and hourly rates
        daily_rate = gross_income / self.freelance_days_per_year
        hourly_rate = daily_rate / self.hours_per_day
        
        # Add markup for freelance benefits/risks
        markup_percentage = 0.15  # 15% markup for benefits, holiday, sick pay, etc.
        daily_rate_with_markup = daily_rate * (1 + markup_percentage)
        hourly_rate_with_markup = hourly_rate * (1 + markup_percentage)
        
        return {
            'scenario_name': scenario_name,
            'gross_annual': gross_income,
            'tax': tax,
            'ni': ni,
            'net_annual': gross_income - tax - ni,
            'daily_rate': daily_rate,
            'hourly_rate': hourly_rate,
            'daily_rate_with_markup': daily_rate_with_markup,
            'hourly_rate_with_markup': hourly_rate_with_markup,
            'use_allowance': use_allowance,
            'markup_percentage': markup_percentage * 100
        }
    
    def generate_pdf_proposal(self, current_pos, scenarios):
        """Generate a professional PDF proposal"""
        filename = f"/Volumes/Marketing/Simone Morciano/python working folder/salary/Freelance_Rate_Proposal_Simone_Morciano_{datetime.now().strftime('%Y%m%d')}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4, 
                              rightMargin=72, leftMargin=72, 
                              topMargin=72, bottomMargin=18)
        
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        story.append(Paragraph("FREELANCE RATE PROPOSAL", title_style))
        story.append(Spacer(1, 12))
        
        # Header information
        header_style = ParagraphStyle(
            'Header',
            parent=styles['Normal'],
            fontSize=12,
            alignment=TA_CENTER,
            spaceAfter=20
        )
        
        story.append(Paragraph(f"<b>From:</b> Simone Morciano", header_style))
        story.append(Paragraph(f"<b>To:</b> The Langham Estate", header_style))
        story.append(Paragraph(f"<b>Date:</b> {datetime.now().strftime('%B %d, %Y')}", header_style))
        story.append(Spacer(1, 20))
        
        # Executive Summary
        story.append(Paragraph("EXECUTIVE SUMMARY", styles['Heading2']))
        
        summary_text = f"""
        Following discussions regarding transitioning from employment to freelance status, 
        I am pleased to present my proposed daily rate structure. This proposal is based on 
        maintaining equivalent compensation to my current employment terms (including a 10% 
        salary adjustment) while working 3.5 days per week at 7.5 hours per day.
        """
        story.append(Paragraph(summary_text, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Current Position Analysis
        story.append(Paragraph("CURRENT EMPLOYMENT ANALYSIS", styles['Heading2']))
        
        # Calculate original values for comparison
        original_total_hours = self.weekly_hours * 52
        original_hourly_rate = self.current_annual_salary / original_total_hours
        original_working_days = self.working_days_per_year - self.annual_leave_days
        original_day_rate = self.current_annual_salary / original_working_days
        adjusted_monthly_net = current_pos['annual_net_estimate'] / 12
        
        current_data = [
            ['Metric', 'Current Value', 'Adjusted Value (+10%)'],
            ['Annual Gross Salary', f"£{self.current_annual_salary:,}", f"£{current_pos['annual_gross']:,.0f}"],
            ['Monthly Net Pay', f"£{self.monthly_net_pay:,.2f}", f"£{adjusted_monthly_net:,.2f}"],
            ['Annual Net (Estimated)', f"£{current_pos['original_annual_net']:,.2f}", f"£{current_pos['annual_net_estimate']:,.2f}"],
            ['Weekly Hours', f"{self.weekly_hours}", f"{self.weekly_hours}"],
            ['Effective Hourly Rate', f"£{original_hourly_rate:.2f}", f"£{current_pos['effective_hourly_rate']:.2f}"],
            ['Working Days (ex. holidays)', f"{original_working_days:.1f}", f"{current_pos['actual_working_days_per_year']:.1f}"],
            ['Actual Day Rate (ex. holidays)', f"£{original_day_rate:.2f}", f"£{current_pos['current_day_rate']:.2f}"],
            ['Annual Leave Days', f"{self.annual_leave_days}", f"{self.annual_leave_days}"]
        ]
        
        current_table = Table(current_data, colWidths=[3*inch, 2*inch, 2*inch])
        current_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(current_table)
        story.append(Spacer(1, 20))
        
        # Proposed Freelance Structure
        story.append(Paragraph("PROPOSED FREELANCE RATE STRUCTURE", styles['Heading2']))
        
        freelance_data = [
            ['Working Pattern', 'Details'],
            ['Days per week', f"{self.freelance_days_per_week}"],
            ['Hours per day', f"{self.hours_per_day}"],
            ['Total weekly hours', f"{self.freelance_hours_per_week}"],
            ['Annual working days', f"{self.freelance_days_per_year:,.0f}"],
        ]
        
        freelance_table = Table(freelance_data, colWidths=[3*inch, 2.5*inch])
        freelance_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgreen),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(freelance_table)
        story.append(Spacer(1, 20))
        
        # Rate Options
        story.append(Paragraph("PROPOSED DAILY RATES", styles['Heading2']))
        
        for scenario_key, scenario in scenarios.items():
            if scenario_key == 'with_allowance':
                story.append(Paragraph(f"Option 1: {scenario['scenario_name']}", styles['Heading3']))
            else:
                story.append(Paragraph(f"Option 2: {scenario['scenario_name']}", styles['Heading3']))
            
            # Create paragraph objects for proper formatting
            daily_rate_text = Paragraph(f"RECOMMENDED DAILY RATE<br/>Base Daily Rate + 15% for benefits/risks", styles['Normal'])
            hourly_rate_text = Paragraph(f"RECOMMENDED HOURLY RATE<br/>Base Hourly Rate + 15% for benefits/risks", styles['Normal'])
            
            rate_data = [
                ['Financial Metric', 'Amount'],
                ['Required Annual Gross', f"£{scenario['gross_annual']:,.0f}"],
                ['Income Tax', f"£{scenario['tax']:,.0f}"],
                ['National Insurance', f"£{scenario['ni']:,.0f}"],
                ['Annual Net Income', f"£{scenario['net_annual']:,.0f}"],
                ['', ''],
                ['Base Daily Rate', f"£{scenario['daily_rate']:,.0f}"],
                ['Base Hourly Rate', f"£{scenario['hourly_rate']:,.2f}"],
                ['', ''],
                [daily_rate_text, f"£{scenario['daily_rate_with_markup']:,.0f}"],
                [hourly_rate_text, f"£{scenario['hourly_rate_with_markup']:,.2f}"]
            ]
            
            rate_table = Table(rate_data, colWidths=[4*inch, 2.5*inch])
            rate_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -3), colors.lightgrey),
                ('BACKGROUND', (0, -2), (-1, -1), colors.yellow),
                ('FONTNAME', (0, -2), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, -2), (-1, -1), 11),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            story.append(rate_table)
            story.append(Spacer(1, 15))
        
        # Justification and Benefits
        story.append(Paragraph("RATE JUSTIFICATION", styles['Heading2']))
        
        justification = f"""
        <b>1. Equivalent Compensation:</b> The proposed rates ensure my net income remains equivalent 
        to my current employment terms, including the anticipated 10% salary increase.<br/><br/>
        
        <b>2. Freelance Premium (15%):</b> The additional 15% markup accounts for:<br/>
        • Loss of paid holiday entitlement ({self.annual_leave_days} days = £{(current_pos['effective_hourly_rate'] * self.hours_per_day * self.annual_leave_days):,.0f})<br/>
        • Loss of sick pay coverage<br/>
        • Absence of pension contributions<br/>
        • Increased administrative responsibilities<br/>
        • Business risk and income variability<br/><br/>
        
        <b>3. Tax Efficiency:</b> Two options are provided to optimize tax efficiency based on 
        overall annual income and personal allowance utilization.<br/><br/>
        
        <b>4. Professional Service:</b> The rates reflect the specialized expertise and dedicated 
        service provided to The Langham Estate.
        """
        
        story.append(Paragraph(justification, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Conclusion
        story.append(Paragraph("CONCLUSION", styles['Heading2']))
        
        conclusion = f"""
        I believe the proposed rates represent fair value for both parties, ensuring continuity 
        of service while providing appropriate compensation for the transition to freelance status. 
        I am open to discussing these proposals and look forward to reaching an agreement that 
        works well for both The Langham Estate and myself.
        
        Please feel free to contact me to discuss any aspects of this proposal.
        
        Kind regards,<br/>
        <b>Simone Morciano</b>
        """
        
        story.append(Paragraph(conclusion, styles['Normal']))
        
        # Build PDF
        doc.build(story)
        return filename

def main():
    calculator = FreelanceRateCalculator()
    current_pos, scenarios = calculator.calculate_freelance_scenarios()
    
    print("=== FREELANCE RATE CALCULATION ===")
    print(f"\nCurrent Employment (with 10% rise):")
    print(f"Annual Gross: £{current_pos['annual_gross']:,.0f}")
    print(f"Estimated Annual Net: £{current_pos['annual_net_estimate']:,.0f}")
    print(f"Effective Hourly Rate: £{current_pos['effective_hourly_rate']:.2f}")
    
    print(f"\nProposed Freelance Working Pattern:")
    print(f"Days per week: {calculator.freelance_days_per_week}")
    print(f"Hours per day: {calculator.hours_per_day}")
    print(f"Annual working days: {calculator.freelance_days_per_year}")
    
    print(f"\n=== RECOMMENDED DAILY RATES ===")
    
    for scenario_key, scenario in scenarios.items():
        print(f"\n{scenario['scenario_name']}:")
        print(f"Required Annual Gross: £{scenario['gross_annual']:,.0f}")
        print(f"Tax: £{scenario['tax']:,.0f}")
        print(f"National Insurance: £{scenario['ni']:,.0f}")
        print(f"Net Annual: £{scenario['net_annual']:,.0f}")
        print(f"Base Daily Rate: £{scenario['daily_rate']:,.0f}")
        print(f"RECOMMENDED Daily Rate (+{scenario['markup_percentage']:.0f}%): £{scenario['daily_rate_with_markup']:,.0f}")
        print(f"RECOMMENDED Hourly Rate (+{scenario['markup_percentage']:.0f}%): £{scenario['hourly_rate_with_markup']:,.2f}")
    
    # Generate PDF
    pdf_filename = calculator.generate_pdf_proposal(current_pos, scenarios)
    print(f"\nPDF proposal generated: {pdf_filename}")
    
    return current_pos, scenarios, pdf_filename

if __name__ == "__main__":
    current_pos, scenarios, pdf_filename = main()
