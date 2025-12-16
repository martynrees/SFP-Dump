#!/usr/bin/env python3
"""
Script to extract SFP serial numbers from Cisco DNA Center inventory.
Focuses on Switches and Hubs device family only.
"""

import csv
from datetime import datetime
from getpass import getpass
from dnacentersdk import DNACenterAPI
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_user_inputs():
    """Prompt user for DNA Center credentials and connection details."""
    print("=" * 60)
    print("DNA Center SFP Serial Number Extraction")
    print("=" * 60)

    dnac_ip = input("Enter DNA Center IP Address: ").strip()
    username = input("Enter Username: ").strip()
    password = getpass("Enter Password: ")

    return dnac_ip, username, password


def connect_to_dnac(dnac_ip, username, password):
    """Establish connection to DNA Center."""
    print("\nConnecting to DNA Center...")

    try:
        dnac = DNACenterAPI(
            base_url=f"https://{dnac_ip}",
            username=username,
            password=password,
            verify=False
        )
        print("✓ Connected successfully")
        return dnac
    except Exception as e:
        print(f"✗ Failed to connect: {e}")
        return None


def get_switches_and_hubs(dnac):
    """Retrieve all devices in the Switches and Hubs family."""
    print("\nRetrieving Switches and Hubs from inventory...")

    try:
        devices = dnac.devices.get_device_list(family="Switches and Hubs")
        device_list = devices.response if hasattr(devices, 'response') else devices
        print(f"✓ Found {len(device_list)} switches/hubs")
        return device_list
    except Exception as e:
        print(f"✗ Failed to retrieve devices: {e}")
        return []


def extract_sfp_serials(dnac, devices):
    """Extract SFP serial numbers from all devices."""
    print("\nExtracting SFP serial numbers...")

    sfp_data = []

    for device in devices:
        device_id = device.get('id')
        device_name = device.get('hostname', 'Unknown')
        device_ip = device.get('managementIpAddress', 'Unknown')

        print(f"  Processing: {device_name} ({device_ip})")

        try:
            # Get physical components for this device
            components = dnac.devices.get_the_details_of_physical_components_of_the_given_device(
                device_uuid=device_id
            )

            component_list = components.response if hasattr(components, 'response') else components

            # Filter for SFP/transceiver components
            for component in component_list:
                component_name = component.get('name', '').upper()
                component_desc = component.get('description', '').upper()

                # Check if this is an SFP/transceiver
                if any(keyword in component_name or keyword in component_desc
                       for keyword in ['SFP', 'TRANSCEIVER', 'OPTIC', 'GBIC']):

                    serial_number = component.get('serialNumber', 'N/A')

                    if serial_number and serial_number != 'N/A':
                        sfp_data.append({
                            'Device Name': device_name,
                            'Device IP': device_ip,
                            'Component Name': component.get('name', 'Unknown'),
                            'Component Description': component.get('description', 'N/A'),
                            'Serial Number': serial_number,
                            'Part Number': component.get('partNumber', 'N/A'),
                            'Vendor': component.get('vendor', 'N/A')
                        })

        except Exception as e:
            print(f"    Warning: Could not retrieve components for {device_name}: {e}")
            continue

    print(f"\n✓ Found {len(sfp_data)} SFP modules")
    return sfp_data


def write_to_csv(sfp_data):
    """Write SFP data to a CSV file with timestamp."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"sfp_serials_{timestamp}.csv"

    print(f"\nWriting data to {filename}...")

    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            if sfp_data:
                fieldnames = sfp_data[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()
                writer.writerows(sfp_data)

                print(f"✓ Successfully wrote {len(sfp_data)} records to {filename}")
            else:
                print("⚠ No SFP data found to write")

        return filename
    except Exception as e:
        print(f"✗ Failed to write CSV: {e}")
        return None


def main():
    """Main execution function."""
    # Get user inputs
    dnac_ip, username, password = get_user_inputs()

    # Connect to DNA Center
    dnac = connect_to_dnac(dnac_ip, username, password)
    if not dnac:
        return

    # Get switches and hubs
    devices = get_switches_and_hubs(dnac)
    if not devices:
        print("No devices found. Exiting.")
        return

    # Extract SFP serial numbers
    sfp_data = extract_sfp_serials(dnac, devices)

    # Write to CSV
    if sfp_data:
        write_to_csv(sfp_data)
    else:
        print("\n⚠ No SFP modules found in inventory")

    print("\n" + "=" * 60)
    print("Extraction complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
