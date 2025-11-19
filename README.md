# Freelance Rate Calculator

A Python application to calculate fair freelance daily and hourly rates based on current employment terms.

## Overview

This calculator helps transition from employment to freelance work by:
- Analyzing current employment terms (salary, hours, benefits)
- Calculating actual day rates (excluding annual leave)
- Adding appropriate markup for freelance risks and expenses
- Generating professional PDF proposals

## Features

- **Current Employment Analysis**: Breaks down salary, net pay, and actual working rates
- **Tax Optimization**: Provides scenarios with and without personal allowance usage
- **Professional PDF Output**: Generates comprehensive proposals ready for client presentation
- **Transparent Calculations**: Shows all calculations and reasoning behind recommended rates

## Current Employment Terms

- Annual Salary: £28,000 (with 10% expected rise to £30,800)
- Weekly Hours: 26.25
- Annual Leave: 12.5 days
- Working Pattern: 3.5 days/week as freelancer (7.5 hours/day)

## Calculated Rates

Based on actual working days (excluding holidays) with 15% markup for:
- Loss of paid sick leave
- Loss of pension contributions  
- Administrative responsibilities
- Business risk and income uncertainty

**Recommended Daily Rate: £143**
**Recommended Hourly Rate: £19.08**

## Usage

1. Install dependencies:
   ```bash
   pip install reportlab matplotlib pandas
   ```

2. Run the calculator:
   ```bash
   python freelance_rate_calculator.py
   ```

3. Generated PDF proposal will be saved as:
   `Freelance_Rate_Proposal_Simone_Morciano_YYYYMMDD.pdf`

## Files

- `freelance_rate_calculator.py`: Main calculator script
- Generated PDF proposals with detailed rate breakdowns and justifications

## Author

Simone Morciano  
Proposal for: The Langham Estate
