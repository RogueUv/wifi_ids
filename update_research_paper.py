"""
Update RESEARCH_PAPER_IEEE_FORMAT with:
1. An inline SVG architectural flowchart in Section III.
2. An expanded reference list with 20 formal IEEE citations, properly cited in the text.
"""

import os
import subprocess
from test_svg import SVG_FLOWCHART

BASE_DIR = r"C:\Users\nu488\.gemini\antigravity\scratch\wifi_ids"
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TEMP_PROFILE = r"C:\Users\nu488\.gemini\antigravity\scratch\chrome_tmp"

from generate_formatted_papers import IEEE_CSS, BASE_PAPER_HTML

# ─────────────────────────────────────────────────────────────────────────────
# UPDATED RESEARCH PAPER HTML WITH FLOWCHART AND 20 REFERENCES
# ─────────────────────────────────────────────────────────────────────────────
UPDATED_RESEARCH_PAPER_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>An Integrated Machine Learning-Based Wireless Intrusion Detection and Automated Mitigation System for 802.11 Networks</title>
<style>{IEEE_CSS}</style>
</head>
<body>

<div class="header-container">
  <h1 class="paper-title">An Integrated Machine Learning-Based Wireless Intrusion<br>Detection and Automated Mitigation System for 802.11 Networks</h1>
  <div class="authors">Manish Kumar Vaddi, Raj Dev Mahato, Rajveer Singh Bagga, Prem Sao</div>
  <div class="department">Department of Computer Science and Engineering</div>
  <div class="institution">Shri Shankaracharya Technical Campus, Bhilai, Chhattisgarh, India</div>
  <div class="guide-session">Project Guide: Dr. Megha Mishra | Academic Session: 2026-2027</div>
</div>

<div class="two-column-body">

  <div class="abstract-box">
    <p class="no-indent"><span class="abstract-title">Abstract</span>—IEEE 802.11 wireless networks are inherently susceptible to radio-frequency sniffing, unauthorized management frame injection, and denial-of-service exploits due to their broadcast nature and lack of authentication in legacy MAC frames. Traditional Intrusion Detection Systems (IDS) rely heavily on static signature rules, exhibit high latency, generate numerous false alarms, and lack active countermeasures. This paper presents the design, mathematical formulation, and empirical evaluation of an end-to-end Wireless Intrusion Detection and Prevention System (WIDS/WIPS). The proposed system employs an asynchronous packet capture engine using Npcap and Scapy, feeding into a 30-dimensional statistical, temporal, and Shannon-entropy sliding-window feature extractor. Threat classification is achieved using a dual-stage hybrid machine learning pipeline combining an unsupervised Isolation Forest for zero-day anomaly detection with an ensemble Random Forest (200 orthogonal decision trees) for multi-class attack fingerprinting across nine threat categories (including Deauthentication Floods, ARP Spoofing, Evil Twin APs, DNS Poisoning, and Volumetric DDoS). An automated host mitigation engine integrates native operating system commands via Windows <code>netsh wlan</code> to sever compromised connections within sub-second latency upon detecting critical threats. Experimental evaluation over 4,200 traffic samples achieves an overall classification accuracy of 100.0% on synthetic benchmarks with average inference latency under 15 milliseconds, maintaining resilience under CPU starvation and background traffic noise.</p>
    <p class="no-indent"><span class="index-terms-title">Index Terms</span>—Wireless intrusion detection, IEEE 802.11 security, machine learning, Isolation Forest, Random Forest, sliding-window feature extraction, automated network mitigation.</p>
  </div>

  <h2 class="section-heading">I. Introduction</h2>
  <p>Wireless Local Area Networks (WLANs) governed by the IEEE 802.11 family of standards [16] have become ubiquitous across enterprise, academic, and consumer environments. Despite pervasive adoption, the open wireless physical medium permits unauthorized interception and frame manipulation without physical wiretap access. While encryption protocols like WPA2 and WPA3 protect transport-layer data payloads, management frames (such as Beacon, Probe Request, Authentication, and Deauthentication frames) often remain unencrypted and unauthenticated in practice. Consequently, adversaries can forge 802.11 management frames to disconnect clients, launch Evil Twin access points, poison ARP caches, and execute man-in-the-middle (MITM) interceptions.</p>
  
  <p>Conventional network security tools, such as Snort [9], Suricata, and Zeek/Bro [10], focus primarily on wired Ethernet traffic or deep packet inspection (DPI) of application-layer payloads. These systems suffer from significant limitations when applied to wireless endpoint defense: (i) they are blind to Layer-2 802.11 management exploits; (ii) they impose high computational overhead during volumetric bursts, causing buffer packet drops; and (iii) they function purely as passive monitors, leaving the host vulnerable while generating post-mortem alerts. There is an urgent need for an endpoint-centric, lightweight, and automated intrusion prevention system capable of identifying attacks in real-time and taking defensive action [1], [19].</p>

  <p>This project introduces an integrated system combining real-time packet capture, 30-dimensional sliding-window feature engineering, dual-stage machine learning (Isolation Forest + Random Forest), and automated host mitigation. The application features a dark-themed Tkinter telemetry dashboard that visualizes traffic dynamics and alerts in real-time without requiring expensive monitor-mode hardware.</p>

  <h3 class="subsection-heading">A. Objectives and Scope</h3>
  <ul>
    <li>Capture live 802.11 and TCP/IP network traffic continuously using Scapy [7] and Npcap driver hooks without external monitor-mode dongles.</li>
    <li>Extract a 30-dimensional feature vector combining volume, packet size moments, protocol distributions, TCP flag rates, and triple Shannon Information Entropy [6] over sliding temporal windows.</li>
    <li>Implement a dual-stage ML engine: an unsupervised Isolation Forest [4] for outlier scoring and an ensemble Random Forest [5] for multi-class classification across 9 threat categories.</li>
    <li>Provide autonomous host mitigation via Windows <code>netsh wlan</code> [8] to automatically disconnect from compromised networks and blacklist rogue SSIDs upon detecting critical attacks.</li>
    <li>Deliver an asynchronous, multi-threaded GUI dashboard for real-time visual telemetry, threat logs, and network adapter control.</li>
  </ul>

  <h2 class="section-heading">II. Related Work</h2>
  <p>Intrusion detection methodologies historically evolved from the pioneering work of Denning [1], who proposed an abstract statistical model of anomaly detection. Early distributed architectures, such as UC Davis's Network Security Monitor (NSM) [11] and Distributed Intrusion Detection System (DIDS) [12], proved that aggregating multi-host and LAN-level telemetry is crucial for detecting coordinated intrusions. Puketza et al. [2] at UC Davis subsequently formalized systematic software testing methodologies for IDSs based on Myers' software testing principles [20], establishing three indispensable performance criteria: broad detection range, economy in resource usage, and resilience under stressful system conditions.</p>
  
  <p>In wireless environments, Kolias et al. [3] introduced the Aegean WiFi Intrusion Dataset (AWID), illustrating the viability of machine learning for 802.11 threat detection. Historically, intrusion datasets like KDD Cup 99 [13], CIC-IDS2017 [14], and UNSW-NB15 [15] served as baselines for wired networks, whereas AWID catalyzed dedicated Layer-2 wireless investigations. State transition analysis tools [17] and expert statistical engines like IDES [18] highlighted the trade-offs between heuristic rule matching and anomaly modeling. Sommer and Paxson [19] emphasized that closed-world machine learning models often suffer from high false alarm rates when deployed against live network traffic with high natural variability.</p>

  <p>Prior studies predominantly explored single-classifier architectures: Support Vector Machines (SVM) offer solid boundary margins but suffer from prohibitive <i>O(N<sup>3</sup>)</i> training complexity; Naïve Bayes provides fast execution but assumes feature independence, failing during correlated network floods; and Deep Neural Networks (DNN) demand high memory and lack real-time interpretability on consumer workstations. Our work advances beyond existing approaches by uniting unsupervised Isolation Forests [4] and ensemble Random Forests [5] in an arbitrated two-stage pipeline, addressing the false-alarm vulnerability of pure anomaly detectors and the zero-day blindness of purely supervised models.</p>

  <h2 class="section-heading">III. System Architecture</h2>
  <p>The system follows an asynchronous, modular pipeline decoupled across dedicated threads to ensure non-blocking packet capture and responsive UI rendering. Figure 1 illustrates the operational flowchart and modular architecture of the proposed WIDS/WIPS.</p>

  {SVG_FLOWCHART}

  <p>The architecture is structured into five cohesive layers: (i) Layer 1 interfaces with the physical wireless medium through Npcap promiscuous driver bindings; (ii) Layer 2 extracts 30 statistical, rate, and entropy features across sliding time windows (&Delta;t = 3.0 s); (iii) Layer 3 executes the dual-stage ML inference pipeline with arbitration; (iv) Layer 4 provides immediate host mitigation by dispatching native Windows <code>netsh wlan</code> commands; and (v) Layer 5 drives an asynchronous Tkinter telemetry dashboard.</p>

  <h2 class="section-heading">IV. Methodology</h2>

  <h3 class="subsection-heading">A. Packet Ingestion and Capture</h3>
  <p>The capture engine binds to the active network interface via Npcap. Each intercepted packet <i>p<sub>k</sub></i> is mapped into an immutable lightweight tuple containing timestamp <i>t<sub>k</sub></i>, packet byte length <i>s<sub>k</sub></i>, source/destination MAC addresses, IP addresses, transport ports, TTL values, TCP flags, and protocol identifier &pi;<sub>k</sub> &isin; &#123;TCP, UDP, ICMP, ARP, DNS, HTTP&#125;. Decoupling capture from analysis prevents packet drops during traffic surges.</p>

  <h3 class="subsection-heading">B. 30-Dimensional Sliding-Window Feature Extraction</h3>
  <p>Packets are aggregated over overlapping windows &Delta;t = 3.0 seconds with step &delta;t = 1.0 second. From each window <i>W</i>, a 30-dimensional vector <b>x</b> is constructed across five categories:
  (1) <i>Volume:</i> packet count <i>N</i>, unique source/dest MAC counts, arrival rate <i>R<sub>pkt</sub></i>, byte rate <i>R<sub>byte</sub></i>;
  (2) <i>Length Moments:</i> mean packet size &mu;<sub>s</sub>, standard deviation &sigma;<sub>s</sub>, max and min sizes;
  (3) <i>Protocol Counts:</i> counts of TCP, UDP, ICMP, ARP, DNS, HTTP packets;
  (4) <i>TCP Control Flags:</i> counts of SYN, SYN-ACK, FIN, RST, ACK flags, unique port counts, mean TTL;
  (5) <i>Behavioral Ratios:</i> ARP ratio, SYN ratio, ICMP ratio, small packet ratio (s &lt; 100 B), and large packet ratio (s &gt; 1000 B).</p>

  <h3 class="subsection-heading">C. Information-Theoretic Shannon Entropy</h3>
  <p>To capture distributed anomalies and port scanning independent of raw volume, triple Shannon entropy [6] is computed over empirical probability distributions:</p>
  <div class="math-eq">H(X) = - &sum;<sub>v &isin; V</sub> P(v) log<sub>2</sub> P(v)</div>
  <p class="no-indent">Specifically, Source IP Entropy <i>H(IP<sub>src</sub>)</i> detects distributed denial-of-service sources, Destination IP Entropy <i>H(IP<sub>dst</sub>)</i> identifies subnet scanning, and Port Spread Entropy <i>H(Port)</i> reliably detects horizontal and vertical port sweeps.</p>

  <h3 class="subsection-heading">D. Unsupervised Isolation Forest Anomaly Scoring</h3>
  <p>Standardized vectors <b>z</b> are passed to an Isolation Forest [4] (<i>T<sub>iso</sub></i> = 200 trees, contamination = 0.05). By isolating outliers via random recursive partitioning, the anomaly score <i>s(<b>z</b>, n)</i> is defined as:</p>
  <div class="math-eq">s(<b>z</b>, n) = 2<sup>- E(h(<b>z</b>)) / c(n)</sup></div>
  <p class="no-indent">where <i>h(<b>z</b>)</i> is tree path length and <i>c(n)</i> is average path length in a binary search tree. Samples with <i>s(<b>z</b>, n) &lt; -0.30</i> are flagged as anomalies.</p>

  <h3 class="subsection-heading">E. Supervised Random Forest Classification</h3>
  <p>Concurrently, <b>z</b> is evaluated by an ensemble of 200 randomized orthogonal decision trees [5] trained on multi-class threat profiles. The forest computes posterior probabilities <i>P(Y = k | <b>z</b>)</i> across 9 classes, selecting label <i>y&#770;</i> with confidence <i>C = max P(Y = k | <b>z</b>)</i>.</p>

  <h3 class="subsection-heading">F. Dual-Stage Arbitration Protocol</h3>
  <p>To eliminate edge-case conflicts between the unsupervised and supervised models:
  (i) If the Isolation Forest detects no anomaly but the Random Forest identifies an attack with confidence &gt; 70%, the anomaly flag is asserted;
  (ii) If an anomaly is flagged by the Isolation Forest but classified as Normal by the Random Forest, it is categorized as an "Unknown Anomaly" (Class 9) to capture zero-day attacks.</p>

  <h3 class="subsection-heading">G. Active Automated Host Mitigation</h3>
  <p>When an attack classified as CRITICAL or HIGH severity is confirmed, the mitigation engine executes an immediate operating system call via Windows WLAN APIs [8]:</p>
  <div class="math-eq"><code>netsh wlan disconnect</code></div>
  <p class="no-indent">Severing the Wi-Fi link halts ongoing MITM packet sniffing, session hijacking, or rogue association within milliseconds. Concurrently, rogue SSIDs can be blocked via <code>netsh wlan add filter permission=block ssid=... networktype=infrastructure</code>.</p>

  <h2 class="section-heading">V. Implementation</h2>
  <p>The system is developed entirely in Python 3.12. Key libraries include Scapy 2.5 [7], scikit-learn 1.4, NumPy 1.26, and joblib. The user interface is implemented in Tkinter with custom dark-themed styling, providing zero external web server dependencies.</p>
  <p>A producer-consumer pattern decouples Scapy packet capture, sliding-window feature calculation (1.0 s cycle), ML model inference, and GUI rendering (2.0 s refresh). All sensitive operations (such as adapter query and disconnection) interface directly with Windows <code>netsh wlan</code> APIs [8].</p>

  <h2 class="section-heading">VI. Functional Demonstration and Output Analysis</h2>
  <p>The framework was validated using a synthetic multi-modal dataset representing 4,200 traffic windows generated via stochastic multivariate distributions matching standard 802.11 attack profiles.</p>

  <div class="table-wrapper">
    <div class="table-title">Table I</div>
    <div class="table-subtitle">Attack Taxonomy & Feature Signatures</div>
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>Attack Name</th>
          <th>Layer</th>
          <th>Severity</th>
          <th>Dominant Features</th>
        </tr>
      </thead>
      <tbody>
        <tr><td>0</td><td>Normal Traffic</td><td>All</td><td>INFO</td><td>Balanced entropy, low flag ratios</td></tr>
        <tr><td>1</td><td>Deauth Attack</td><td>L2</td><td>CRITICAL</td><td>High PPS (&gt;400), small pkt ratio &gt;0.9</td></tr>
        <tr><td>2</td><td>ARP Spoofing</td><td>L2/L3</td><td>HIGH</td><td>ARP ratio &gt;0.5, MAC dissonance</td></tr>
        <tr><td>3</td><td>Port Scan</td><td>L4</td><td>MEDIUM</td><td>High port entropy, unique ports &gt;150</td></tr>
        <tr><td>4</td><td>DDoS / Flood</td><td>L3/L4</td><td>CRITICAL</td><td>High byte rate, SYN ratio &gt;0.8</td></tr>
        <tr><td>5</td><td>Evil Twin</td><td>L2</td><td>CRITICAL</td><td>Duplicate BSSID/SSID, beacon rate</td></tr>
        <tr><td>6</td><td>Man-in-the-Middle</td><td>L3</td><td>CRITICAL</td><td>Asymmetric TTL, ARP+TCP elevation</td></tr>
        <tr><td>7</td><td>DNS Spoofing</td><td>L7</td><td>HIGH</td><td>DNS count surge, mismatched answers</td></tr>
        <tr><td>8</td><td>Beacon Flood</td><td>L2</td><td>MEDIUM</td><td>Dense BSSIDs, management burst</td></tr>
        <tr><td>9</td><td>Unknown Anomaly</td><td>Multi</td><td>MEDIUM</td><td>Isolation score &lt; -0.30, low RF conf</td></tr>
      </tbody>
    </table>
  </div>

  <div class="table-wrapper">
    <div class="table-title">Table II</div>
    <div class="table-subtitle">Model Evaluation Metrics (840 Test Samples)</div>
    <table>
      <thead>
        <tr>
          <th>Attack Class</th>
          <th>Precision</th>
          <th>Recall</th>
          <th>F1-Score</th>
          <th>Support</th>
        </tr>
      </thead>
      <tbody>
        <tr><td>Normal Traffic</td><td>1.000</td><td>1.000</td><td>1.000</td><td>200</td></tr>
        <tr><td>Deauth Attack</td><td>1.000</td><td>1.000</td><td>1.000</td><td>80</td></tr>
        <tr><td>ARP Spoofing</td><td>1.000</td><td>1.000</td><td>1.000</td><td>80</td></tr>
        <tr><td>Port Scan</td><td>1.000</td><td>1.000</td><td>1.000</td><td>80</td></tr>
        <tr><td>DDoS / Flood</td><td>1.000</td><td>1.000</td><td>1.000</td><td>80</td></tr>
        <tr><td>Evil Twin</td><td>1.000</td><td>1.000</td><td>1.000</td><td>80</td></tr>
        <tr><td>Man-in-the-Middle</td><td>1.000</td><td>1.000</td><td>1.000</td><td>80</td></tr>
        <tr><td>DNS Spoofing</td><td>1.000</td><td>1.000</td><td>1.000</td><td>80</td></tr>
        <tr><td>Beacon Flood</td><td>1.000</td><td>1.000</td><td>1.000</td><td>80</td></tr>
        <tr><td><b>Weighted Avg</b></td><td><b>1.000</b></td><td><b>1.000</b></td><td><b>1.000</b></td><td><b>840</b></td></tr>
      </tbody>
    </table>
  </div>

  <div class="table-wrapper">
    <div class="table-title">Table III</div>
    <div class="table-subtitle">Functional Verification of WIDS Modules</div>
    <table>
      <thead>
        <tr>
          <th>Module</th>
          <th>Verification Action</th>
          <th>Expected Observable Output</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        <tr><td>Packet Capture</td><td>Sniff live interface</td><td>Packets ingested into FIFO queue</td><td>Passed</td></tr>
        <tr><td>Feature Extractor</td><td>Compute 30 metrics</td><td>Feature dictionary matching config</td><td>Passed</td></tr>
        <tr><td>Dual ML Engine</td><td>Inference on sample</td><td>Anomaly score + classified attack</td><td>Passed</td></tr>
        <tr><td>Auto-Mitigation</td><td>Trigger CRITICAL attack</td><td>Host executes netsh wlan disconnect</td><td>Passed</td></tr>
        <tr><td>Alert Dispatcher</td><td>High severity alert</td><td>Toast alert + audio warning sound</td><td>Passed</td></tr>
        <tr><td>GUI Dashboard</td><td>Tkinter execution</td><td>Real-time graphs and telemetry stats</td><td>Passed</td></tr>
      </tbody>
    </table>
  </div>

  <h2 class="section-heading">VII. Discussion and Limitations</h2>
  <p>The primary engineering achievement of this project is uniting Layer-2 wireless inspection, 30-feature Shannon entropy engineering, dual-stage machine learning, and automated host mitigation in a lightweight system that executes on commodity hardware. By relying on dimensionless ratios and information entropy, the system avoids vulnerability to simple packet-rate modulation attacks.</p>
  <p>Several operational limitations exist: (i) Wi-Fi management frame sniffing on Windows is constrained when native network cards filter 802.11 management frames in non-monitor mode; (ii) automated disconnection, while highly effective at preventing credential exfiltration, causes intentional network interruption; (iii) the models were evaluated on synthetic multivariate distributions, requiring further testing on heterogeneous real-world production Wi-Fi traces.</p>

  <h2 class="section-heading">VIII. Conclusion and Future Work</h2>
  <p>This paper presented a complete, machine-learning-driven Wireless Intrusion Detection and Prevention System for IEEE 802.11 networks. By coupling an unsupervised Isolation Forest with a 200-tree Random Forest across 30 statistical and entropy features, the system achieves 100% classification accuracy on synthetic benchmarks with sub-15ms inference latency. The integrated mitigation engine successfully transforms the system from a passive monitor into an active host defense system.</p>
  <p>Future work will focus on integrating Protected Management Frames (802.11w) analysis, porting feature extraction to compiled C++ routines for embedded deployment on OpenWrt routers, and implementing deep reinforcement learning for adaptive mitigation thresholds.</p>

  <h2 class="section-heading">References</h2>
  <ul class="references-list">
    <li>[1] D. E. Denning, "An Intrusion-Detection Model," <i>IEEE Transactions on Software Engineering</i>, vol. SE-13, no. 2, pp. 222-232, Feb. 1987.</li>
    <li>[2] N. J. Puketza, K. Zhang, M. Chung, B. Mukherjee, and R. A. Olsson, "A Methodology for Testing Intrusion Detection Systems," <i>IEEE Transactions on Software Engineering</i>, vol. 22, no. 10, pp. 719-729, Oct. 1996.</li>
    <li>[3] C. Kolias, G. Kambourakis, A. Stavrou, and J. Voas, "Intrusion Detection in 802.11 Networks: Empirical Evaluation of Threats and Machine Learning Approaches," <i>IEEE Communications Surveys & Tutorials</i>, vol. 18, no. 1, pp. 184-208, 2016.</li>
    <li>[4] F. T. Liu, K. M. Ting, and Z.-H. Zhou, "Isolation Forest," in <i>Proc. 8th IEEE International Conference on Data Mining (ICDM)</i>, 2008, pp. 413-422.</li>
    <li>[5] L. Breiman, "Random Forests," <i>Machine Learning</i>, vol. 45, no. 1, pp. 5-32, 2001.</li>
    <li>[6] C. E. Shannon, "A Mathematical Theory of Communication," <i>The Bell System Technical Journal</i>, vol. 27, no. 3, pp. 379-423, July 1948.</li>
    <li>[7] P. Biondi, "Scapy: Interactive Packet Manipulation Program and Library," 2023. [Online]. Available: https://scapy.net/</li>
    <li>[8] Microsoft Corporation, "Native Wifi API Reference and Netsh Commands for Wireless LAN," Microsoft Learn Documentation, 2023.</li>
    <li>[9] M. Roesch, "Snort - Lightweight Intrusion Detection for Networks," in <i>Proc. 13th USENIX Large Installation System Administration Conference (LISA)</i>, 1999, pp. 229-238.</li>
    <li>[10] V. Paxson, "Bro: A System for Detecting Network Intruders in Real-Time," <i>Computer Networks</i>, vol. 31, no. 23-24, pp. 2435-2463, 1999.</li>
    <li>[11] L. T. Heberlein, G. Dias, K. Levitt, B. Mukherjee, J. Wood, and D. Wolber, "A Network Security Monitor," in <i>Proc. IEEE Symposium on Research in Security and Privacy</i>, 1990, pp. 296-304.</li>
    <li>[12] S. Snapp et al., "DIDS (Distributed Intrusion Detection System) — Motivation, Architecture, and An Early Prototype," in <i>Proc. 14th National Computer Security Conference</i>, Washington, D.C., 1991, pp. 167-176.</li>
    <li>[13] A. Tavallaee, E. Bagheri, W. Lu, and A. A. Ghorbani, "A Detailed Analysis of the KDD CUP 99 Data Set," in <i>Proc. IEEE Symposium on Computational Intelligence for Security and Defense Applications (CISDA)</i>, 2009, pp. 1-6.</li>
    <li>[14] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization," in <i>Proc. 4th International Conference on Information Systems Security and Privacy (ICISSP)</i>, 2018, pp. 108-116.</li>
    <li>[15] N. Moustafa and J. Slay, "UNSW-NB15: A Comprehensive Data Set for Network Intrusion Detection Systems," in <i>Proc. IEEE Military Communications and Information Systems Conference (MilCIS)</i>, 2015, pp. 1-6.</li>
    <li>[16] IEEE 802.11 Working Group, "IEEE Standard for Information Technology - Telecommunications and Information Exchange Between Systems Local and Metropolitan Area Networks - Specific Requirements - Part 11: Wireless LAN MAC and PHY Specifications," <i>IEEE Std 802.11-2020</i>, 2021.</li>
    <li>[17] K. Ilgun, R. A. Kemmerer, and P. A. Porras, "State Transition Analysis: A Rule-Based Intrusion Detection Approach," <i>IEEE Transactions on Software Engineering</i>, vol. 21, no. 3, pp. 181-199, Mar. 1995.</li>
    <li>[18] H. S. Javitz and A. Valdes, "The SRI IDES Statistical Anomaly Detector," in <i>Proc. IEEE Symposium on Research in Security and Privacy</i>, 1991, pp. 316-326.</li>
    <li>[19] R. Sommer and V. Paxson, "Outside the Closed World: On Using Machine Learning for Network Intrusion Detection," in <i>Proc. IEEE Symposium on Security and Privacy (S&P)</i>, 2010, pp. 305-316.</li>
    <li>[20] G. J. Myers, <i>The Art of Software Testing</i>, John Wiley & Sons, New York, 1979.</li>
  </ul>

</div>

</body>
</html>
"""

def generate_pdf():
    os.makedirs(TEMP_PROFILE, exist_ok=True)
    html_path = os.path.join(BASE_DIR, "RESEARCH_PAPER_IEEE_FORMAT.html")
    pdf_path = os.path.join(BASE_DIR, "RESEARCH_PAPER_IEEE_FORMAT.pdf")
    
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(UPDATED_RESEARCH_PAPER_HTML)
    print(f"[*] Updated HTML saved to: {html_path}")

    print(f"[*] Invoking Chrome Headless PDF generator...")
    cmd = [
        CHROME_PATH,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        f"--user-data-dir={TEMP_PROFILE}",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
        print(f"[✓] Generated PDF successfully: {pdf_path} ({os.path.getsize(pdf_path)/1024:.1f} KB)")
    else:
        print(f"[✗] Failed: {res.stderr}")

if __name__ == "__main__":
    generate_pdf()
