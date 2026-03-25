"""
Odoo Community MCP Server for AI Employee
Provides accounting and ERP capabilities via Odoo JSON-RPC API (Odoo 19+)
Gold Tier Requirement
"""

import asyncio
import json
import logging
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class OdooConfig(BaseModel):
    """Odoo connection configuration"""
    url: str = Field(..., description="Odoo server URL (e.g., http://localhost:8069)")
    db: str = Field(..., description="Database name")
    username: str = Field(..., description="Username/email")
    password: str = Field(..., description="Password or API key")
    timeout: int = Field(default=30, description="Request timeout in seconds")


class InvoiceRequest(BaseModel):
    """Invoice creation request"""
    partner_name: str
    partner_email: Optional[str] = None
    amount: float
    description: str
    due_days: int = Field(default=7, description="Payment due in days")
    invoice_date: Optional[str] = None


class OdooMCPServer:
    """
    MCP Server that provides Odoo ERP integration
    Supports: Invoices, Customers, Products, Accounting
    """

    def __init__(self, config_path: str = None):
        self.config_path = Path(config_path) if config_path else Path("./odoo_config.json")
        self.logger = self._setup_logging()
        self.config = None
        self.uid = None  # Odoo user ID after authentication

    def _setup_logging(self):
        """Set up logging for the MCP server"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)

    async def initialize(self, config_path: str = None):
        """Initialize the MCP server and connect to Odoo"""
        self.logger.info("Initializing Odoo MCP Server")
        
        if config_path:
            self.config_path = Path(config_path)
        
        await self._load_config()
        await self._authenticate()

    async def _load_config(self):
        """Load Odoo configuration"""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                config_data = json.load(f)
                self.config = OdooConfig(**config_data)
                self.logger.info(f"Loaded Odoo config for: {self.config.url}")
        else:
            # Create default config template
            default_config = {
                "url": "http://localhost:8069",
                "db": "odoo",
                "username": "admin",
                "password": "admin",
                "timeout": 30
            }
            with open(self.config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            self.logger.warning(f"Created default Odoo config at {self.config_path}")
            self.config = OdooConfig(**default_config)

    async def _authenticate(self):
        """Authenticate with Odoo and get user ID"""
        try:
            url = f"{self.config.url}/jsonrpc"
            payload = {
                "jsonrpc": "2.0",
                "method": "call",
                "params": {
                    "service": "common",
                    "method": "authenticate",
                    "args": [self.config.db, self.config.username, self.config.password, {}]
                },
                "id": 1
            }
            
            response = requests.post(url, json=payload, timeout=self.config.timeout)
            result = response.json()
            
            if "result" in result:
                self.uid = result["result"]
                self.logger.info(f"Authenticated with Odoo, user ID: {self.uid}")
            else:
                self.logger.error(f"Odoo authentication failed: {result}")
                raise Exception("Odoo authentication failed")
                
        except Exception as e:
            self.logger.error(f"Odoo connection error: {str(e)}")
            raise

    def _execute(self, model: str, method: str, args: list = None, kwargs: dict = None):
        """Execute a method on an Odoo model"""
        if not self.uid:
            raise Exception("Not authenticated with Odoo")
        
        url = f"{self.config.url}/jsonrpc"
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "service": "object",
                "method": "execute_kw",
                "args": [
                    self.config.db,
                    self.uid,
                    self.config.password,
                    model,
                    method,
                    args or [],
                    kwargs or {}
                ]
            },
            "id": 1
        }
        
        response = requests.post(url, json=payload, timeout=self.config.timeout)
        result = response.json()
        
        if "result" in result:
            return result["result"]
        else:
            raise Exception(f"Odoo error: {result.get('error', 'Unknown error')}")

    async def create_invoice(self, request: InvoiceRequest) -> Dict[str, Any]:
        """Create an invoice in Odoo"""
        try:
            self.logger.info(f"Creating invoice for {request.partner_name}, amount: {request.amount}")
            
            # Find or create partner
            partner_id = await self._find_or_create_partner(request)
            
            # Create invoice
            invoice_vals = {
                "move_type": "out_invoice",
                "partner_id": partner_id,
                "invoice_date": request.invoice_date or datetime.now().strftime("%Y-%m-%d"),
                "invoice_date_due": self._calculate_due_date(request.due_days),
                "name": f"INV/{datetime.now().strftime('%Y/%m/%d')}/{request.partner_name.replace(' ', '_')[:10]}",
                "invoice_line_ids": [
                    (0, 0, {
                        "name": request.description,
                        "quantity": 1,
                        "price_unit": request.amount,
                    })
                ]
            }
            
            invoice_id = self._execute("account.move", "create", [invoice_vals])
            self.logger.info(f"Created invoice ID: {invoice_id}")
            
            return {
                "status": "success",
                "invoice_id": invoice_id,
                "partner_id": partner_id,
                "amount": request.amount,
                "due_date": invoice_vals["invoice_date_due"],
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error creating invoice: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def _find_or_create_partner(self, request: InvoiceRequest) -> int:
        """Find existing partner or create new one"""
        # Search for existing partner by email or name
        domain = []
        if request.partner_email:
            domain = [("email", "=", request.partner_email)]
        else:
            domain = [("name", "=", request.partner_name)]
        
        partners = self._execute("res.partner", "search_read", [domain], {"limit": 1})
        
        if partners:
            self.logger.info(f"Found existing partner: {partners[0]['name']}")
            return partners[0]["id"]
        
        # Create new partner
        partner_vals = {
            "name": request.partner_name,
            "email": request.partner_email,
            "customer_rank": 1,
        }
        
        partner_id = self._execute("res.partner", "create", [partner_vals])
        self.logger.info(f"Created new partner ID: {partner_id}")
        return partner_id

    def _calculate_due_date(self, due_days: int) -> str:
        """Calculate due date from today"""
        from datetime import timedelta
        due_date = datetime.now() + timedelta(days=due_days)
        return due_date.strftime("%Y-%m-%d")

    async def get_invoices(self, partner_id: int = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Get list of invoices"""
        try:
            domain = []
            if partner_id:
                domain = [("partner_id", "=", partner_id)]
            
            invoices = self._execute(
                "account.move", 
                "search_read", 
                [domain],
                {
                    "fields": ["name", "partner_id", "amount_total", "state", "invoice_date", "invoice_date_due"],
                    "limit": limit,
                    "order": "invoice_date desc"
                }
            )
            
            return invoices
            
        except Exception as e:
            self.logger.error(f"Error getting invoices: {str(e)}")
            return []

    async def get_account_summary(self) -> Dict[str, Any]:
        """Get accounting summary"""
        try:
            # Get total receivables
            receivables = self._execute(
                "account.move", 
                "search_read", 
                [[("move_type", "=", "out_invoice"), ("state", "=", "posted")]],
                {"fields": ["amount_total"]}
            )
            
            total_receivable = sum(inv.get("amount_total", 0) for inv in receivables)
            
            # Get total payables
            payables = self._execute(
                "account.move", 
                "search_read", 
                [[("move_type", "=", "in_invoice"), ("state", "=", "posted")]],
                {"fields": ["amount_total"]}
            )
            
            total_payable = sum(inv.get("amount_total", 0) for inv in payables)
            
            return {
                "total_receivable": total_receivable,
                "total_payable": total_payable,
                "net_position": total_receivable - total_payable,
                "invoice_count": len(receivables),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting account summary: {str(e)}")
            return {
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def confirm_invoice(self, invoice_id: int) -> Dict[str, Any]:
        """Confirm/post an invoice"""
        try:
            self._execute("account.move", "action_post", [[invoice_id]])
            self.logger.info(f"Confirmed invoice ID: {invoice_id}")
            
            return {
                "status": "success",
                "invoice_id": invoice_id,
                "state": "posted",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error confirming invoice: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }


# MCP Server entry point
async def main():
    """Main entry point for Odoo MCP Server"""
    server = OdooMCPServer()
    await server.initialize()
    
    # Example usage
    invoice_request = InvoiceRequest(
        partner_name="Test Customer",
        partner_email="test@example.com",
        amount=5000.0,
        description="Consulting Services",
        due_days=14
    )
    
    result = await server.create_invoice(invoice_request)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
