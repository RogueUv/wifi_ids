from scapy.all import sniff, conf
from scapy.interfaces import get_working_ifaces
print("Testing interfaces...")
for i in get_working_ifaces():
    print(f"Trying {i.name}...")
    try:
        pkts = sniff(iface=i, timeout=2)
        print(f"  Captured {len(pkts)} packets")
    except Exception as e:
        print(f"  Error: {e}")
print("\nTrying Default (None)...")
try:
    pkts = sniff(timeout=2)
    print(f"  Captured {len(pkts)} packets")
except Exception as e:
    print(f"  Error: {e}")
