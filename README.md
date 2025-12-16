# SFP Serial Number Extraction Tool

This script extracts serial numbers of all SFP modules from Cisco DNA Center inventory, focusing on Switches and Hubs only.

## Prerequisites

- Python 3.7 or higher
- Access to Cisco DNA Center
- Valid DNA Center credentials with read permissions

## Setup

### 1. Create a Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

### 2. Install Required Package

```bash
pip install dnacentersdk
```

## Running the Script

1. Ensure your virtual environment is activated (you should see `(venv)` in your terminal prompt)

2. Run the script:
   ```bash
   python extract_sfp_serials.py
   ```

3. When prompted, provide:
   - **DNA Center IP Address**: The IP address or hostname of your DNA Center
   - **Username**: Your DNA Center username
   - **Password**: Your DNA Center password (input will be hidden)

## Output

The script generates a CSV file named `sfp_serials_YYYYMMDD_HHMMSS.csv` containing:

- Device Name
- Device IP
- Component Name
- Component Description
- Serial Number
- Part Number
- Vendor

Each run creates a unique file with a timestamp to prevent overwriting previous exports.

## Notes

- The script only queries devices in the "Switches and Hubs" family
- SSL certificate verification is disabled (suitable for lab environments)
- The script will skip devices that don't respond or have no SFP modules installed
