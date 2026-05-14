# ?? Firewall Entity Documentation

Setup data minimum

```json
settings = {
    "Name": "TEST Network Policy Rule",
    "IPFamily": "IPv4",
    "Status": "Enable",
    "Position": "Top",
    "PolicyType": "Network",
}
```

Result

```json
{
    "Name": "TEST Network Policy Rule",
    "Description": None,
    "IPFamily": "IPv4",
    "Status": "Enable",
    "Position": "Top",
    "PolicyType": "Network",
    "NetworkPolicy": {
        "Action": "Accept",                 # "Accept", "Drop", "Reject"
        "LogTraffic": "Disable",            # "Enable", "Disable"
        "SkipLocalDestined": "Disable",
        "Schedule": "All The Time",         # one from List of scheduled time
        "DSCPMarking": "0",                 # one from List of options
        "WebFilter": "None",                # one from List of options
        "WebCategoryBaseQoSPolicy": None,   # "Enable", "Disable" if "WebFilter" presend
        "BlockQuickQuic": "Disable",
        "ScanVirus": "Disable",
        "ZeroDayProtection": "Disable",
        "ProxyMode": "Disable",
        "DecryptHTTPS": "Disable",
        "ApplicationControl": "None",       # one from List of options
        "ApplicationBaseQoSPolicy": None,   # "Enable", "Disable" if "ApplicationControl" presend
        "IntrusionPrevention": "None",      # one from List of options
        "TrafficShappingPolicy": "None",    # one from List of options
        "ScanSMTP": "Disable",
        "ScanSMTPS": "Disable",
        "ScanIMAP": "Disable",
        "ScanIMAPS": "Disable",
        "ScanPOP3": "Disable",
        "ScanPOP3S": "Disable",
        "ScanFTP": "Disable",
        "SourceSecurityHeartbeat": "Disable",
        "MinimumSourceHBPermitted": "No Restriction",     # one from "GREEN", "YELLOW", "No Restriction" 
        "DestSecurityHeartbeat": "Disable",
        "MinimumDestinationHBPermitted": "No Restriction" # one from "GREEN", "YELLOW", "No Restriction" 
    }
}
```
