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
        # For part-time work: total hours / hours per day
        actual_working_days_per_year = total_hours_per_year / self.hours_per_day
        
        # Calculate current day rate based on basic hourly rate and hours worked
        # This represents what you actually earn per working day
        current_day_rate = self.basic_rate * self.hours_per_day * (1 + self.expected_rise)
        
        return {
            'annual_gross': annual_gross,
            'annual_net_estimate': adjusted_annual_net,
            'original_annual_net': original_annual_net,
            'total_hours_per_year': total_hours_per_year,
            'effective_hourly_rate': effective_hourly_rate,
            'actual_working_days_per_year': actual_working_days_per_year,
            'current_day_rate': current_day_rate
        }
    
    def calculate_tax_and_ni(self, annual_income, use_personal_allowance=True, allowance_fraction=1.0):
        """Calculate income tax and National Insurance
        
        Args:
            annual_income: Annual gross income
            use_personal_allowance: Whether to use personal allowance at all
            allowance_fraction: What fraction of personal allowance to use (0.0 to 1.0)
        """
        if use_personal_allowance:
            allowance_to_use = self.personal_allowance * allowance_fraction
            taxable_income = max(0, annual_income - allowance_to_use)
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
        
        # First calculate to match current net (no markup)
        target_net_base = current_pos['annual_net_estimate']
        
        # Then add 20% for lost benefits/risks
        markup_percentage = 0.20
        target_net_with_markup = target_net_base * (1 + markup_percentage)
        
        scenarios = {}
        
        # With proportional personal allowance (3.5/5 = 70%)
        allowance_fraction = self.freelance_days_per_week / 5.0
        scenarios['proportional_allowance'] = self._calculate_scenario(
            target_net_base, target_net_with_markup, True, 
            f"Proportional Personal Allowance ({allowance_fraction:.0%})", 
            current_pos['current_day_rate'], allowance_fraction, markup_percentage
        )
        
        return current_pos, scenarios
    
    def _calculate_scenario(self, target_net_base, target_net_with_markup, use_allowance, 
                           scenario_name, current_day_rate, allowance_fraction, markup_percentage):
        """Calculate required daily rate for a scenario"""
        
        # First: Calculate gross needed to match current net (no markup)
        gross_base = target_net_base * 1.4  # Starting estimate
        for _ in range(20):  # Max iterations
            tax_base, ni_base = self.calculate_tax_and_ni(gross_base, use_allowance, allowance_fraction)
            net_base = gross_base - tax_base - ni_base
            if abs(net_base - target_net_base) < 100:  # Within £100
                break
            ratio = target_net_base / net_base if net_base > 0 else 1.2
            gross_base *= ratio
        
        daily_rate_base = gross_base / self.freelance_days_per_year
        hourly_rate_base = daily_rate_base / self.hours_per_day
        
        # Second: Calculate gross needed with 20% markup for benefits/risks
        gross_with_markup = target_net_with_markup * 1.4  # Starting estimate
        for _ in range(20):  # Max iterations
            tax_markup, ni_markup = self.calculate_tax_and_ni(gross_with_markup, use_allowance, allowance_fraction)
            net_markup = gross_with_markup - tax_markup - ni_markup
            if abs(net_markup - target_net_with_markup) < 100:  # Within £100
                break
            ratio = target_net_with_markup / net_markup if net_markup > 0 else 1.2
            gross_with_markup *= ratio
        
        daily_rate_with_markup = gross_with_markup / self.freelance_days_per_year
        hourly_rate_with_markup = daily_rate_with_markup / self.hours_per_day
        
        return {
            'scenario_name': scenario_name,
            # Base figures (matching current net)
            'gross_annual_base': gross_base,
            'tax_base': tax_base,
            'ni_base': ni_base,
            'net_annual_base': gross_base - tax_base - ni_base,
            'daily_rate_base': daily_rate_base,
            'hourly_rate_base': hourly_rate_base,
            # With markup figures (+ 20% for benefits/risks)
            'gross_annual': gross_with_markup,
            'tax': tax_markup,
            'ni': ni_markup,
            'net_annual': gross_with_markup - tax_markup - ni_markup,
            'daily_rate_with_markup': daily_rate_with_markup,
            'hourly_rate_with_markup': hourly_rate_with_markup,
            # Other info
            'daily_rate': current_day_rate,
            'hourly_rate': current_day_rate / self.hours_per_day,
            'use_allowance': use_allowance,
            'allowance_fraction': allowance_fraction,
            'markup_percentage': markup_percentage * 100
        }
    
    def generate_pdf_proposal(self, current_pos, scenarios):
        """Generate a professional PDF proposal"""
        filename = f"D:\\Python playfolder\\rates\\Freelance_Rate_Proposal_Simone_Morciano_{datetime.now().strftime('%Y%m%d')}.pdf"
        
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
        original_working_days = original_total_hours / self.hours_per_day
        original_day_rate = self.basic_rate * self.hours_per_day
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
        story.append(Paragraph("PROPOSED DAILY RATE", styles['Heading2']))
        
        for scenario_key, scenario in scenarios.items():
            story.append(Paragraph(f"{scenario['scenario_name']}", styles['Heading3']))
            
            # Create paragraph objects for proper formatting
            section1_header = Paragraph(f"<b>TO MATCH CURRENT NET (£{scenario['net_annual_base']:,.0f}):</b>", styles['Normal'])
            section2_header = Paragraph(f"<b>WITH {scenario['markup_percentage']:.0f}% MARKUP FOR BENEFITS/RISKS:</b>", styles['Normal'])
            recommended_daily = Paragraph(f"<b>RECOMMENDED DAILY RATE</b><br/>(with {scenario['markup_percentage']:.0f}% for benefits/risks)", styles['Normal'])
            recommended_hourly = Paragraph(f"<b>RECOMMENDED HOURLY RATE</b><br/>(with {scenario['markup_percentage']:.0f}% for benefits/risks)", styles['Normal'])
            
            # Calculate detailed tax breakdown for base scenario
            allowance_used_base = self.personal_allowance * scenario['allowance_fraction']
            taxable_income_base = max(0, scenario['gross_annual_base'] - allowance_used_base)
            
            # Calculate detailed tax breakdown for markup scenario
            allowance_used_markup = self.personal_allowance * scenario['allowance_fraction']
            taxable_income_markup = max(0, scenario['gross_annual'] - allowance_used_markup)
            
            # Round recommended rates
            rounded_daily = 220  # Round up from 219.70
            rounded_hourly = 30  # Round up from 29.29
            
            rate_data = [
                ['Financial Metric', 'Amount'],
                [section1_header, ''],
                ['Required Annual Gross', f"£{scenario['gross_annual_base']:,.0f}"],
                ['Personal Allowance (Full: £{:,})'.format(self.personal_allowance), f"£{self.personal_allowance:,.0f}"],
                ['Personal Allowance Used ({:.0f}%)'.format(scenario['allowance_fraction'] * 100), f"£{allowance_used_base:,.0f}"],
                ['Taxable Income', f"£{taxable_income_base:,.0f}"],
                ['Income Tax (20%)', f"£{scenario['tax_base']:,.0f}"],
                ['National Insurance (9%)', f"£{scenario['ni_base']:,.0f}"],
                ['Net Income', f"£{scenario['net_annual_base']:,.0f}"],
                ['Daily Rate Needed', f"£{scenario['daily_rate_base']:.2f}"],
                ['Hourly Rate Needed', f"£{scenario['hourly_rate_base']:.2f}"],
                ['', ''],
                [section2_header, ''],
                ['Required Annual Gross', f"£{scenario['gross_annual']:,.0f}"],
                ['Personal Allowance (Full: £{:,})'.format(self.personal_allowance), f"£{self.personal_allowance:,.0f}"],
                ['Personal Allowance Used ({:.0f}%)'.format(scenario['allowance_fraction'] * 100), f"£{allowance_used_markup:,.0f}"],
                ['Taxable Income', f"£{taxable_income_markup:,.0f}"],
                ['Income Tax (20%)', f"£{scenario['tax']:,.0f}"],
                ['National Insurance (9%)', f"£{scenario['ni']:,.0f}"],
                ['Net Income', f"£{scenario['net_annual']:,.0f}"],
                ['', ''],
                [recommended_daily, f"£{rounded_daily}"],
                [recommended_hourly, f"£{rounded_hourly}"]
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
        <b>1. Equivalent Compensation:</b> The proposed rates are based on my current daily earnings 
        of £{current_pos['current_day_rate']:.2f} per day (£{current_pos['current_day_rate']/self.hours_per_day:.2f}/hour), 
        including the anticipated 10% salary increase.<br/><br/>
        
        <b>2. Freelance Premium (20%):</b> The additional 20% markup accounts for:<br/>
        • Loss of paid holiday entitlement ({self.annual_leave_days} days = £{(current_pos['current_day_rate'] * self.annual_leave_days):,.2f})<br/>
        • Loss of sick pay coverage<br/>
        • Absence of pension contributions<br/>
        • Increased administrative responsibilities<br/>
        • Business risk and income variability<br/>
        • Self-employment costs (insurance, accounting, etc.)<br/><br/>
        
        <b>3. Tax Efficiency:</b> The proposed rate uses a proportional personal allowance allocation:<br/>
        • Full personal allowance for 2024/25: £{self.personal_allowance:,}<br/>
        • Proportional allocation (working {self.freelance_days_per_week} of 5 days): £{int(self.personal_allowance * self.freelance_days_per_week / 5.0):,} (70%)<br/>
        • This fairly reflects that this freelance work represents 70% of a standard full-time working week<br/><br/>
        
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
