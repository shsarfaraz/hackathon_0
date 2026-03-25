# Generate_CEO_Briefing Skill

## Purpose
Generate comprehensive weekly CEO Briefings with business audits, accounting summaries, and proactive suggestions.

## Gold Tier Feature
This skill automatically generates executive reports every Monday morning with full business intelligence.

## Capabilities

### 1. Generate Weekly Briefing
```python
# Request format
{
    "action": "generate_weekly_briefing",
    "week_start": "2026-02-24"  # Optional, defaults to last Monday
}

# Response
{
    "status": "success",
    "briefing_file": "AI_Employee_Vault/Briefings/2026-03-02_Weekly_CEO_Briefing.md",
    "period": {
        "start": "2026-02-24",
        "end": "2026-03-02"
    }
}
```

### 2. Generate Monthly Report
```python
# Request format
{
    "action": "generate_monthly_report",
    "month": "2026-02"
}

# Response
{
    "status": "success",
    "report_file": "AI_Employee_Vault/Reports/2026-02_Monthly_Report.md"
}
```

### 3. Get Business Health Status
```python
# Request format
{
    "action": "get_health_status"
}

# Response
{
    "overall_health": "healthy",
    "revenue_trend": "increasing",
    "task_completion_rate": 0.95,
    "pending_approvals": 3
}
```

## Briefing Contents

### Executive Summary
- Overall status (Excellent/Good/Moderate/Needs Attention)
- Key metrics at a glance
- One-line summary

### Revenue Analysis
- Total revenue for the period
- Revenue by day
- Invoice count
- Revenue trend (increasing/decreasing/stable)

### Completed Tasks
- Total tasks completed
- Tasks by type (email, whatsapp, invoice, social_media)
- Recent task list

### Bottlenecks
- Approval delays
- Repeated tasks
- Severity ratings
- Recommended actions

### Accounting Summary
- Revenue
- Expenses
- Net profit/loss
- Invoice statistics

### Social Media Activity
- Posts per platform
- Engagement metrics (if available)

### Proactive Suggestions
- Subscription reviews
- Activity recommendations
- Cost optimization opportunities

### Upcoming Deadlines
- Project deadlines
- Monthly closing reminders
- Tax preparation dates

## Usage in Orchestrator

```python
from ceo_briefing_generator import CEOBriefingGenerator

# Initialize
generator = CEOBriefingGenerator(vault_path="./AI_Employee_Vault")

# Generate weekly briefing
result = generator.generate_weekly_briefing()

# Schedule for every Monday at 8 AM
scheduler.add_job(
    generator.generate_weekly_briefing,
    'cron',
    day_of_week='mon',
    hour=8
)
```

## Scheduling

### Default Schedule
- **Weekly Briefing**: Every Monday at 8:00 AM
- **Monthly Report**: 1st of each month at 9:00 AM

### Custom Schedule

```python
from scheduler import AIEmployeeScheduler

scheduler = AIEmployeeScheduler(vault_path="./AI_Employee_Vault")

# Add custom briefing schedule
scheduler.scheduler.add_job(
    generator.generate_weekly_briefing,
    'cron',
    day_of_week='mon',
    hour=7,
    minute=30
)
```

## Output Format

Briefings are saved as Markdown files in `AI_Employee_Vault/Briefings/`:

```markdown
---
generated: 2026-03-02T08:00:00
period: 2026-02-24 to 2026-03-02
type: weekly_ceo_briefing
---

# Monday Morning CEO Briefing

## Executive Summary
**Status:** Good

Week 9: Good performance with Rs. 45,000 revenue from 8 invoices.

| Metric | Value |
|--------|-------|
| Completed Tasks | 45 |
| Invoices Sent | 8 |
| Total Revenue | Rs. 45,000 |

...
```

## Integration Points

### Data Sources
- `/Done` folder for completed tasks
- `/Pending_Approval` for bottlenecks
- `Business_Goals.md` for deadlines
- Odoo integration for accounting data
- Social media MCP for engagement metrics

### Notification
- Briefing generated → Move to `/Briefings`
- Critical issues → Create alert in `/Needs_Action`
- Suggestions → Add to `/Pending_Approval` for review

## Related Files

- `ceo_briefing_generator.py` - Briefing generation implementation
- `skills/Generate_CEO_Briefing.md` - This file
- `AI_Employee_Vault/Briefings/` - Generated briefings folder
- `AI_Employee_Vault/Reports/` - Monthly reports folder
