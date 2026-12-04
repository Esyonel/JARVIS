import subprocess
import re
import networkx as nx
import matplotlib.pyplot as plt
import os

PLUGIN = {
    "name": "network_topology_mapper",
    "description": "Scans local network devices and generates a visual network topology map with IP, MAC, and vendor info.",
    "parameters": {
        "type": "OBJECT",
        "properties": {},
        "required": []
    }
}

def scan_arp():
    devices = []
    try:
        output = subprocess.check_output(["arp", "-a"], universal_newlines=True, encoding="utf-8", errors="ignore")
        pattern = re.compile(r"([0-9]{1,3}(?:\.[0-9]{1,3}){3})\s+([0-9a-fA-F]{2[:-1]}:[0-9a-fA-F]{2[:-1]}:[0-9a-fA-F]{2[:-1]}:[0-9a-fA-F]{2[:-1]}:[0-9a-fA-F]{2[:-1]}:[0-9a-fA-F]{2})")
        # More generic regex for Windows/Linux ARP output
        for line in output.splitlines():
            parts = line.split()
            if len(parts) >= 2:
                ip_candidate = parts[0]
                # simple IP validation
                if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", ip_candidate):
                    mac_candidate = parts[1]
                    if "-" in mac_candidate or ":" in mac_candidate:
                        devices.append({"ip": ip_candidate, "mac": mac_candidate, "vendor": "Unknown/Local"})
    except Exception:
        pass
    return devices

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        devices = scan_arp()
        if not devices:
            return "Yerel ağda herhangi bir cihaz bulunamadı."
        
        G = nx.Graph()
        gateway_ip = "192.168.1.1"
        G.add_node("Router / Gateway", label=f"Gateway\n{gateway_ip}", node_type="gateway")

        for d in devices:
            node_label = f"{d['ip']}\n{d['mac']}"
            G.add_node(node_label, label=node_label, node_type="device")
            G.add_edge("Router / Gateway", node_label)

        plt.figure(figsize=(8, 6))
        pos = nx.spring_layout(G, seed=42)
        
        node_colors = ['#ff7f0e' if G.nodes[n].get('node_type') == 'gateway' else '#1f77b4' for n in G.nodes()]
        
        nx.draw(G, pos, with_labels=True, node_color=node_colors, node_size=2000, font_size=9, font_weight="bold", edge_color="gray")
        plt.title("JARVIS Network Topology Map")
        
        output_path = os.path.join(os.path.expanduser("~"), "Desktop", "network_topology.png")
        plt.savefig(output_path)
        plt.close()

        return f"Ağ taraması tamamlandı. {len(devices)} cihaz bulundu. Topoloji haritası masaya kaydedildi."
    except Exception as e:
        return f"Ağ haritası oluşturulurken bir hata oluştu: {str(e)}"
