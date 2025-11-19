# 🔍 Site Scout

A beautiful, professional CLI tool for website health monitoring with live terminal updates.

## Features

✨ **Live Dashboard** - Real-time progress updates with Rich library
🎨 **Color-Coded Results** - Green/yellow/red status indicators
⚡ **Async Performance** - Concurrent URL checking with httpx
🛡️ **Graceful Errors** - Beautiful error messages, no ugly tracebacks
📊 **Summary Statistics** - Instant health overview

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Make executable (Unix/Mac)
chmod +x site-scout.py
```

## Usage

```bash
# Basic scan
./site-scout.py example.com

# With HTTPS URL
./site-scout.py https://github.com

# Verbose mode (shows full errors)
./site-scout.py example.com --verbose

# Using Python directly
python site-scout.py example.com
```

## What It Does

1. **Validates** the target URL
2. **Scans** the main page + 5 common sub-pages:
   - `/about`
   - `/contact`
   - `/blog`
   - `/products`
   - `/services`
3. **Displays** live results with:
   - HTTP status codes (color-coded)
   - Response times in milliseconds
   - Health indicators (✓/✗/↻)
4. **Summarizes** total scans, healthy pages, errors, and average response time

## Example Output

```
╭────────────────────────────────────────────────────╮
│                                                    │
│  SITE SCOUT                                        │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━   │
│  Website Health Monitor & Crawler                 │
│                                                    │
╰────────────────────────────────────────────────────╯

→ Target: https://example.com

╭───────────────── Live Results ─────────────────────╮
│           Scan Results                             │
│ ┏━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━┓   │
│ ┃ URL            ┃ Status ┃ Time    ┃ Health┃   │
│ ┡━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━┩   │
│ │ example.com    │  200   │  245ms  │   ✓   │   │
│ │ /about         │  200   │  189ms  │   ✓   │   │
│ │ /contact       │  404   │  156ms  │   ✗   │   │
│ └────────────────┴────────┴─────────┴───────┘   │
╰────────────────────────────────────────────────────╯
```

## Error Handling

- **Invalid URL**: Shows helpful error panel
- **Network errors**: Gracefully handled with error status
- **Timeouts**: 10-second timeout with clear indication
- **Ctrl+C**: Clean cancellation message

## Color Guide

**Status Codes:**
- 🟢 Green (200-299): Success
- 🟡 Yellow (300-399): Redirect
- 🔴 Red (400-599): Error

**Response Times:**
- 🟢 Green: < 200ms (Fast)
- 🟡 Yellow: 200-500ms (Medium)
- 🔴 Red: > 500ms (Slow)

## Tech Stack

- **typer**: Modern CLI framework
- **rich**: Beautiful terminal formatting
- **httpx**: Async HTTP client
- **asyncio**: Concurrent execution
