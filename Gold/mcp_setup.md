# Model Context Protocol (MCP) Configuration for Claude Code

This configuration enables Claude Code to use the MCP servers for external actions.

## Installation

1. Install Claude Code if not already installed
2. Create the MCP configuration file at `~/.config/claude-code/mcp.json`

## MCP Configuration File

Create `~/.config/claude-code/mcp.json` with the following content:

```json
{
  "servers": [
    {
      "name": "email-mcp",
      "command": "python",
      "args": ["mcp_servers/email_mcp.py"],
      "env": {
        "EMAIL_CONFIG_PATH": "./email_config.json"
      }
    },
    {
      "name": "browser-mcp",
      "command": "python",
      "args": ["mcp_servers/browser_mcp.py"]
    }
  ]
}
```

## Usage

Once configured, Claude Code will be able to use these capabilities:

- Send emails via the email-mcp server
- Perform web automation via the browser-mcp server
- Access files via the built-in filesystem capabilities

## Environment Variables

For email configuration, set up `email_config.json` with your SMTP settings:

```json
{
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 587,
  "email_address": "your-email@gmail.com",
  "password": "your-app-password"
}
```

Note: For Gmail, use App Passwords instead of your regular password.