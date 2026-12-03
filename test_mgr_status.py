from scanners import get_scanner_manager

mgr = get_scanner_manager()
overview = mgr.get_status_overview(force_refresh=True)

print("Active scanner ID:", overview['active_scanner_id'])
print("Configured slots:")
for slot in overview['slots']:
    print(f" - {slot['adapter_id']}: {slot['display_name']} -> {slot['status_label']} (can_capture: {slot['can_capture']})")

print("Biometric candidates on USB bus:")
for dev in overview['hardware_summary']['biometric_candidates']:
    print(f" - {dev['name']} ({dev['vendor_name']} {dev['model_name']})")
