"""
CEO Briefing Generator for AI Employee
Generates Weekly Business and Accounting Audit Reports
Gold Tier Requirement
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import yaml

try:
    from gemini_wrapper import GeminiWrapper
except ImportError:
    GeminiWrapper = None


class CEOBriefingGenerator:
    """
    Generates comprehensive CEO Briefings with business and accounting audits
    Runs weekly (every Monday morning) to provide executive summary
    """

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        
        # Define directories first (before logging)
        self.briefings_dir = self.vault_path / "Briefings"
        self.reports_dir = self.vault_path / "Reports"
        self.logs_dir = self.vault_path / "Logs"
        
        # Ensure directories exist
        self.briefings_dir.mkdir(exist_ok=True)
        self.reports_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        
        # Initialize logging after directories are defined
        self.logger = self.setup_logging()

        # Initialize AI wrapper if available
        self.ai_wrapper = None
        if GeminiWrapper:
            try:
                self.ai_wrapper = GeminiWrapper()
            except Exception as e:
                self.logger.warning(f"AI wrapper not available: {str(e)}")

    def setup_logging(self):
        """Set up logging"""
        log_file = self.logs_dir / f"ceo_briefing_{datetime.now().strftime('%Y%m%d')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        return logging.getLogger(__name__)

    def generate_weekly_briefing(self, week_start: datetime = None) -> Dict[str, Any]:
        """Generate comprehensive weekly CEO briefing"""
        if week_start is None:
            # Default to last Monday
            today = datetime.now()
            week_start = today - timedelta(days=today.weekday(), weeks=1)
        
        week_end = week_start + timedelta(days=6)
        
        self.logger.info(f"Generating weekly briefing for {week_start.date()} to {week_end.date()}")
        
        # Collect data from various sources
        briefing_data = {
            "period": {
                "start": week_start.strftime("%Y-%m-%d"),
                "end": week_end.strftime("%Y-%m-%d"),
                "generated_at": datetime.now().isoformat()
            },
            "executive_summary": self._generate_executive_summary(week_start, week_end),
            "revenue_analysis": self._analyze_revenue(week_start, week_end),
            "completed_tasks": self._analyze_completed_tasks(week_start, week_end),
            "bottlenecks": self._identify_bottlenecks(week_start, week_end),
            "accounting_summary": self._generate_accounting_summary(week_start, week_end),
            "social_media_summary": self._generate_social_media_summary(week_start, week_end),
            "proactive_suggestions": self._generate_proactive_suggestions(week_start, week_end),
            "upcoming_deadlines": self._identify_upcoming_deadlines(week_start, week_end)
        }
        
        # Generate the briefing document
        briefing_content = self._format_briefing(briefing_data)
        
        # Save the briefing
        briefing_file = self.briefings_dir / f"{week_end.strftime('%Y-%m-%d')}_Weekly_CEO_Briefing.md"
        briefing_file.write_text(briefing_content, encoding='utf-8')
        
        self.logger.info(f"Weekly briefing saved to {briefing_file}")

        return {
            "status": "success",
            "briefing_file": str(briefing_file),
            "period": briefing_data["period"],
            "timestamp": datetime.now().isoformat()
        }

    def generate_monthly_briefing(self, month: int = None, year: int = None) -> Dict[str, Any]:
        """Generate monthly CEO briefing"""
        if month is None or year is None:
            # Default to last month
            today = datetime.now()
            if today.month == 1:
                month = 12
                year = today.year - 1
            else:
                month = today.month - 1
                year = today.year

        month_start = datetime(year, month, 1)
        if month == 12:
            month_end = datetime(year, 12, 31)
        else:
            month_end = datetime(year, month + 1, 1) - timedelta(days=1)

        self.logger.info(f"Generating monthly briefing for {month_start.strftime('%B %Y')}")

        # Collect data from various sources
        briefing_data = {
            "period": {
                "month": month_start.strftime('%B %Y'),
                "start": month_start.strftime("%Y-%m-%d"),
                "end": month_end.strftime("%Y-%m-%d"),
                "generated_at": datetime.now().isoformat()
            },
            "executive_summary": self._generate_executive_summary(month_start, month_end),
            "revenue_analysis": self._analyze_revenue(month_start, month_end),
            "completed_tasks": self._analyze_completed_tasks(month_start, month_end),
            "bottlenecks": self._identify_bottlenecks(month_start, month_end),
            "accounting_summary": self._generate_accounting_summary(month_start, month_end),
            "social_media_summary": self._generate_social_media_summary(month_start, month_end),
            "proactive_suggestions": self._generate_proactive_suggestions(month_start, month_end),
            "upcoming_deadlines": self._identify_upcoming_deadlines(month_start, month_end)
        }

        # Generate the briefing document
        briefing_content = self._format_briefing(briefing_data)

        # Save the briefing
        briefing_file = self.briefings_dir / f"{month_end.strftime('%Y-%m-%d')}_Monthly_CEO_Briefing.md"
        briefing_file.write_text(briefing_content, encoding='utf-8')

        self.logger.info(f"Monthly briefing saved to {briefing_file}")

        return {
            "status": "success",
            "briefing_file": str(briefing_file),
            "period": briefing_data["period"],
            "timestamp": datetime.now().isoformat()
        }

    def _generate_executive_summary(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """Generate executive summary"""
        # Count completed tasks
        done_dir = self.vault_path / "Done"
        completed_count = 0
        
        if done_dir.exists():
            for file in done_dir.glob("*.md"):
                try:
                    file_time = datetime.fromtimestamp(file.stat().st_mtime)
                    if week_start <= file_time <= week_end:
                        completed_count += 1
                except:
                    pass
        
        # Get invoice count
        invoice_count = 0
        total_revenue = 0.0
        
        # Check for invoice files in Done folder
        if done_dir.exists():
            for file in done_dir.glob("*INVOICE*.md"):
                try:
                    content = file.read_text(encoding='utf-8')
                    # Try to extract amount
                    import re
                    amount_match = re.search(r'Rs\.?\s*(\d+(?:,\d{3})*(?:\.\d+)?)', content, re.IGNORECASE)
                    if amount_match:
                        amount_str = amount_match.group(1).replace(',', '')
                        total_revenue += float(amount_str)
                        invoice_count += 1
                except:
                    pass
        
        # Determine overall status
        if total_revenue > 50000:
            status = "Excellent"
        elif total_revenue > 20000:
            status = "Good"
        elif total_revenue > 0:
            status = "Moderate"
        else:
            status = "Needs Attention"
        
        return {
            "status": status,
            "completed_tasks": completed_count,
            "invoices_sent": invoice_count,
            "total_revenue": total_revenue,
            "one_liner": f"Week {week_start.strftime('%W')}: {status} performance with Rs. {total_revenue:,.0f} revenue from {invoice_count} invoices."
        }

    def _analyze_revenue(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """Analyze revenue for the period"""
        revenue_data = {
            "total": 0.0,
            "invoices": [],
            "by_day": {},
            "trend": "stable"
        }
        
        done_dir = self.vault_path / "Done"
        if not done_dir.exists():
            return revenue_data
        
        import re
        
        for file in done_dir.glob("*.md"):
            try:
                content = file.read_text(encoding='utf-8')
                
                # Look for invoice patterns
                if any(keyword in content.lower() for keyword in ['invoice', 'payment', 'received', 'paid']):
                    amount_match = re.search(r'Rs\.?\s*(\d+(?:,\d{3})*(?:\.\d+)?)', content, re.IGNORECASE)
                    if amount_match:
                        amount_str = amount_match.group(1).replace(',', '')
                        amount = float(amount_str)
                        
                        file_time = datetime.fromtimestamp(file.stat().st_mtime)
                        if week_start <= file_time <= week_end:
                            revenue_data["total"] += amount
                            revenue_data["invoices"].append({
                                "file": file.name,
                                "amount": amount,
                                "date": file_time.strftime("%Y-%m-%d")
                            })
                            
                            # Group by day
                            day_key = file_time.strftime("%Y-%m-%d")
                            revenue_data["by_day"][day_key] = revenue_data["by_day"].get(day_key, 0) + amount
            except:
                pass
        
        # Determine trend
        if len(revenue_data["by_day"]) > 1:
            days = sorted(revenue_data["by_day"].keys())
            first_half = sum(revenue_data["by_day"][d] for d in days[:len(days)//2])
            second_half = sum(revenue_data["by_day"][d] for d in days[len(days)//2:])
            
            if second_half > first_half * 1.2:
                revenue_data["trend"] = "increasing"
            elif first_half > second_half * 1.2:
                revenue_data["trend"] = "decreasing"
        
        return revenue_data

    def _analyze_completed_tasks(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """Analyze completed tasks"""
        done_dir = self.vault_path / "Done"
        tasks = []
        
        if not done_dir.exists():
            return {"total": 0, "tasks": [], "by_type": {}}
        
        for file in done_dir.glob("*.md"):
            try:
                file_time = datetime.fromtimestamp(file.stat().st_mtime)
                if week_start <= file_time <= week_end:
                    content = file.read_text(encoding='utf-8')
                    
                    # Determine task type
                    task_type = "general"
                    if "EMAIL" in file.name.upper():
                        task_type = "email"
                    elif "WHATSAPP" in file.name.upper():
                        task_type = "whatsapp"
                    elif "INVOICE" in file.name.upper():
                        task_type = "invoice"
                    elif "LINKEDIN" in file.name.upper():
                        task_type = "social_media"
                    
                    tasks.append({
                        "file": file.name,
                        "type": task_type,
                        "completed_at": file_time.isoformat()
                    })
            except:
                pass
        
        # Group by type
        by_type = {}
        for task in tasks:
            task_type = task["type"]
            by_type[task_type] = by_type.get(task_type, 0) + 1
        
        return {
            "total": len(tasks),
            "tasks": tasks[-10:],  # Last 10 tasks
            "by_type": by_type
        }

    def _identify_bottlenecks(self, week_start: datetime, week_end: datetime) -> List[Dict[str, Any]]:
        """Identify bottlenecks and delays"""
        bottlenecks = []
        
        # Check Pending_Approval folder for old items
        pending_dir = self.vault_path / "Pending_Approval"
        if pending_dir.exists():
            for file in pending_dir.glob("*.md"):
                try:
                    file_time = datetime.fromtimestamp(file.stat().st_mtime)
                    age_days = (datetime.now() - file_time).days
                    
                    if age_days > 2:
                        bottlenecks.append({
                            "type": "approval_delay",
                            "file": file.name,
                            "age_days": age_days,
                            "severity": "high" if age_days > 5 else "medium",
                            "recommendation": f"Review and approve/reject {file.name}"
                        })
                except:
                    pass
        
        # Check for repeated tasks (same file pattern created multiple times)
        needs_action_dir = self.vault_path / "Needs_Action"
        if needs_action_dir.exists():
            file_names = [f.name for f in needs_action_dir.glob("*.md")]
            from collections import Counter
            duplicates = [item for item, count in Counter(file_names).items() if count > 1]
            
            for dup in duplicates:
                bottlenecks.append({
                    "type": "repeated_task",
                    "file": dup,
                    "severity": "medium",
                    "recommendation": "Investigate why this task keeps recurring"
                })
        
        return bottlenecks

    def _generate_accounting_summary(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """Generate accounting summary"""
        summary = {
            "revenue": 0.0,
            "expenses": 0.0,
            "net": 0.0,
            "invoices_sent": 0,
            "invoices_pending": 0,
            "notes": []
        }
        
        done_dir = self.vault_path / "Done"
        import re
        
        if done_dir.exists():
            for file in done_dir.glob("*.md"):
                try:
                    content = file.read_text(encoding='utf-8')
                    amount_match = re.search(r'Rs\.?\s*(\d+(?:,\d{3})*(?:\.\d+)?)', content, re.IGNORECASE)
                    
                    if amount_match:
                        amount_str = amount_match.group(1).replace(',', '')
                        amount = float(amount_str)
                        
                        file_time = datetime.fromtimestamp(file.stat().st_mtime)
                        if week_start <= file_time <= week_end:
                            if any(word in content.lower() for word in ['invoice', 'received', 'payment']):
                                summary["revenue"] += amount
                                summary["invoices_sent"] += 1
                            elif any(word in content.lower() for word in ['expense', 'paid', 'bill']):
                                summary["expenses"] += amount
                except:
                    pass
        
        summary["net"] = summary["revenue"] - summary["expenses"]
        
        # Add notes
        if summary["revenue"] > 0:
            summary["notes"].append(f"Generated Rs. {summary['revenue']:,.0f} in revenue")
        if summary["expenses"] > 0:
            summary["notes"].append(f"Incurred Rs. {summary['expenses']:,.0f} in expenses")
        if summary["net"] > 0:
            summary["notes"].append(f"Net profit: Rs. {summary['net']:,.0f}")
        elif summary["net"] < 0:
            summary["notes"].append(f"Net loss: Rs. {abs(summary['net']):,.0f}")
        
        return summary

    def _generate_social_media_summary(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """Generate social media activity summary"""
        summary = {
            "linkedin_posts": 0,
            "posts": []
        }
        
        done_dir = self.vault_path / "Done"
        
        if done_dir.exists():
            for file in done_dir.glob("LINKEDIN*.md"):
                try:
                    file_time = datetime.fromtimestamp(file.stat().st_mtime)
                    if week_start <= file_time <= week_end:
                        summary["linkedin_posts"] += 1
                        summary["posts"].append({
                            "file": file.name,
                            "posted_at": file_time.isoformat()
                        })
                except:
                    pass
        
        return summary

    def _generate_proactive_suggestions(self, week_start: datetime, week_end: datetime) -> List[Dict[str, Any]]:
        """Generate proactive suggestions based on patterns"""
        suggestions = []
        
        # Check for subscription patterns in expenses
        done_dir = self.vault_path / "Done"
        subscription_keywords = ['subscription', 'monthly', 'annual', 'recurring']
        
        if done_dir.exists():
            for file in done_dir.glob("*.md"):
                try:
                    content = file.read_text(encoding='utf-8').lower()
                    if any(kw in content for kw in subscription_keywords):
                        suggestions.append({
                            "type": "subscription_review",
                            "title": "Review Subscriptions",
                            "description": "Consider reviewing recurring subscriptions for cost optimization",
                            "priority": "medium"
                        })
                        break
                except:
                    pass
        
        # Check for low activity
        completed_count = 0
        if done_dir.exists():
            for file in done_dir.glob("*.md"):
                try:
                    file_time = datetime.fromtimestamp(file.stat().st_mtime)
                    if week_start <= file_time <= week_end:
                        completed_count += 1
                except:
                    pass
        
        if completed_count < 5:
            suggestions.append({
                "type": "low_activity",
                "title": "Increase Activity",
                "description": f"Only {completed_count} tasks completed this week. Consider increasing outreach.",
                "priority": "high"
            })
        
        # Check for unpaid invoices
        pending_dir = self.vault_path / "Pending_Approval"
        if pending_dir.exists() and len(list(pending_dir.glob("*.md"))) > 3:
            suggestions.append({
                "type": "pending_approvals",
                "title": "Clear Pending Approvals",
                "description": f"{len(list(pending_dir.glob('*.md')))} items awaiting approval. Review needed.",
                "priority": "high"
            })
        
        return suggestions

    def _identify_upcoming_deadlines(self, week_start: datetime, week_end: datetime) -> List[Dict[str, Any]]:
        """Identify upcoming deadlines"""
        deadlines = []
        
        # Check Business_Goals.md for project deadlines
        goals_file = self.vault_path / "Business_Goals.md"
        if goals_file.exists():
            try:
                content = goals_file.read_text(encoding='utf-8')
                
                import re
                # Look for date patterns
                date_patterns = re.findall(r'(\w+\s+\d{1,2}(?:st|nd|rd|th)?(?:,\s*\d{4})?)', content)
                
                for date_str in date_patterns[:5]:  # Limit to 5
                    deadlines.append({
                        "type": "project_deadline",
                        "description": f"Deadline mentioned: {date_str}",
                        "source": "Business_Goals.md"
                    })
            except:
                pass
        
        # Add standard deadlines
        today = datetime.now()
        
        # End of month (tax prep reminder)
        end_of_month = (today.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        if (end_of_month - today).days <= 7:
            deadlines.append({
                "type": "monthly_closing",
                "description": f"Month-end closing due on {end_of_month.strftime('%Y-%m-%d')}",
                "days_remaining": (end_of_month - today).days
            })
        
        return deadlines

    def _format_briefing(self, data: Dict[str, Any]) -> str:
        """Format briefing data as Markdown"""
        exec_summary = data["executive_summary"]
        revenue = data["revenue_analysis"]
        tasks = data["completed_tasks"]
        bottlenecks = data["bottlenecks"]
        accounting = data["accounting_summary"]
        social = data["social_media_summary"]
        suggestions = data["proactive_suggestions"]
        deadlines = data["upcoming_deadlines"]
        
        content = f"""---
generated: {data["period"]["generated_at"]}
period: {data["period"]["start"]} to {data["period"]["end"]}
type: weekly_ceo_briefing
---

# Monday Morning CEO Briefing

## Executive Summary

**Status:** {exec_summary["status"]}

{exec_summary["one_liner"]}

| Metric | Value |
|--------|-------|
| Completed Tasks | {exec_summary["completed_tasks"]} |
| Invoices Sent | {exec_summary["invoices_sent"]} |
| Total Revenue | Rs. {exec_summary["total_revenue"]:,.0f} |

---

## Revenue Analysis

### Overview
- **Total Revenue:** Rs. {revenue["total"]:,.0f}
- **Trend:** {revenue["trend"]}
- **Invoices:** {len(revenue["invoices"])}

### Revenue by Day
"""
        
        for day, amount in sorted(revenue["by_day"].items()):
            content += f"- **{day}:** Rs. {amount:,.0f}\n"
        
        content += f"""
---

## Completed Tasks

**Total:** {tasks["total"]} tasks completed

### By Type
"""
        
        for task_type, count in tasks["by_type"].items():
            content += f"- **{task_type}:** {count}\n"
        
        content += f"""
### Recent Tasks
"""
        
        for task in tasks["tasks"][-5:]:
            content += f"- [x] {task['file']} ({task['type']})\n"
        
        content += f"""
---

## Bottlenecks

"""
        
        if bottlenecks:
            for bottleneck in bottlenecks:
                severity_emoji = "🔴" if bottleneck["severity"] == "high" else "🟡"
                content += f"{severity_emoji} **{bottleneck['type']}**: {bottleneck['file']}\n"
                content += f"   - Age: {bottleneck.get('age_days', 'N/A')} days\n"
                content += f"   - Action: {bottleneck['recommendation']}\n\n"
        else:
            content += "✅ No significant bottlenecks identified.\n"
        
        content += f"""
---

## Accounting Summary

| Category | Amount |
|----------|--------|
| Revenue | Rs. {accounting["revenue"]:,.0f} |
| Expenses | Rs. {accounting["expenses"]:,.0f} |
| **Net** | **Rs. {accounting["net"]:,.0f}** |

### Notes
"""
        
        for note in accounting["notes"]:
            content += f"- {note}\n"
        
        content += f"""
---

## Social Media Activity

- **LinkedIn Posts:** {social["linkedin_posts"]}

---

## Proactive Suggestions

"""
        
        if suggestions:
            for i, suggestion in enumerate(suggestions, 1):
                priority_emoji = "🔴" if suggestion["priority"] == "high" else "🟡"
                content += f"{i}. {priority_emoji} **{suggestion['title']}**\n"
                content += f"   - {suggestion['description']}\n\n"
        else:
            content += "✅ No specific suggestions at this time.\n"
        
        content += f"""
---

## Upcoming Deadlines

"""
        
        if deadlines:
            for deadline in deadlines:
                days = deadline.get('days_remaining', 'N/A')
                content += f"- 📅 **{deadline['description']}**\n"
                if days != 'N/A':
                    content += f"   - Days remaining: {days}\n"
        else:
            content += "No upcoming deadlines identified.\n"
        
        content += f"""
---

*Generated by AI Employee v1.0 (Gold Tier)*
"""
        
        return content


# Main entry point
def main():
    """Generate weekly CEO briefing"""
    vault_path = Path("./AI_Employee_Vault")
    
    generator = CEOBriefingGenerator(str(vault_path))
    result = generator.generate_weekly_briefing()
    
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
