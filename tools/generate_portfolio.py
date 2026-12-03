from pathlib import Path
from html import escape
import json
import re

ROOT = Path(__file__).resolve().parents[1]
AUTHOR = "Tariq Hussain"
E = ROOT / "evidence"
P = ROOT / "portfolio"

BG = "#081426"
PANEL = "#12243b"
BLUE = "#38bdf8"
GREEN = "#34d399"
RED = "#fb7185"
AMBER = "#fbbf24"
WHITE = "#f1f5f9"
MUTED = "#94a3b8"

def text(x,y,s,size=24,color=WHITE,anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" '
        f'font-size="{size}" fill="{color}" '
        f'text-anchor="{anchor}">{escape(str(s))}</text>'
    )

def rect(x,y,w,h,color=PANEL,r=14):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
        f'rx="{r}" fill="{color}"/>'
    )

def save(category,num,title,subtitle,body,source):
    name = re.sub(r"[^a-z0-9]+","-",title.lower()).strip("-")
    path = P/category/f"{num:02d}-{name}.svg"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'width="1600" height="900" viewBox="0 0 1600 900">',
        rect(0,0,1600,900,BG,0),
        rect(0,0,1600,10,BLUE,0),
        text(65,65,"SHOPFAST | KUBERNETES SECURITY LAB",22,BLUE),
        text(65,130,title,44),
        text(65,180,subtitle,24,MUTED),
        *body,
        rect(65,805,1470,2,MUTED,0),
        text(65,842,f"Evidence: {source}",18,MUTED),
        text(65,875,f"Author: {AUTHOR}",21,BLUE),
        text(1535,875,f"{num:02d} / 30",20,MUTED,"end"),
        "</svg>"
    ]
    path.write_text("\n".join(svg))
    print("CREATED:",path.relative_to(ROOT))

def cards(category,num,title,subtitle,items,source):
    body=[]
    for i,(label,value,detail) in enumerate(items):
        x=65+(i%2)*750
        y=220+(i//2)*185
        body.extend([
            rect(x,y,720,165),
            text(x+25,y+40,label,23,MUTED),
            text(x+25,y+92,value,38,GREEN),
            text(x+25,y+133,detail,20)
        ])
    save(category,num,title,subtitle,body,source)

def flow(category,num,title,subtitle,items,source):
    body=[]
    n=len(items)
    w= min(325, int((1470-(n-1)*35)/n))
    total=n*w+(n-1)*35
    start=(1600-total)/2
    for i,(label,detail) in enumerate(items):
        x=start+i*(w+35)
        body.extend([
            rect(x,340,w,190),
            rect(x,340,w,7,BLUE,0),
            text(x+w/2,410,label,25,WHITE,"middle"),
            text(x+w/2,465,detail,19,MUTED,"middle")
        ])
        if i<n-1:
            body.append(text(x+w+17,440,"→",30,BLUE,"middle"))
    save(category,num,title,subtitle,body,source)

def bars(num,title,subtitle,rows,source):
    body=[]
    maximum=max(v for _,v,_ in rows) or 1
    step=min(105,520/len(rows))
    for i,(label,value,color) in enumerate(rows):
        y=235+i*step
        body.extend([
            text(70,y+25,label,23),
            rect(440,y,950,40,PANEL,6),
            rect(440,y,max(3,950*value/maximum),40,color,6),
            text(1450,y+29,value,26,WHITE,"middle")
        ])
    save("analytics",num,title,subtitle,body,source)

def bench(path):
    raw=path.read_text()
    return [
        int(re.findall(rf"(\d+) checks {status}",raw)[-1])
        for status in ["PASS","FAIL","WARN"]
    ]

def vulns(path):
    data=json.loads(path.read_text())
    allv=[
        v for result in data.get("Results",[])
        for v in result.get("Vulnerabilities") or []
    ]
    return [
        sum(v.get("Severity")==s for v in allv)
        for s in ["HIGH","CRITICAL"]
    ]

before=bench(ROOT/"bench-before.txt")
after=bench(ROOT/"bench-after.txt")
final=bench(E/"bench-challenge-final.txt")

old=vulns(E/"trivy-old-image.json")
web=vulns(E/"trivy-web-image.json")
candidate=vulns(E/"trivy-candidate-image.json")

validation=(E/"validation-final.txt").read_text()
assert "Result: 30 passed, 0 failed" in validation

# 01-08: Architecture
architectures=[
("Cluster architecture","Two-node kind security environment",
 [("Ubuntu host","Docker Engine"),("Control plane","Kubernetes 1.30"),("Worker","Shop workloads")],
 "kind-config.yaml; nodes-after-calico.txt"),
("Container networking","Calico network enforcement",
 [("Web pod","Shop namespace"),("Calico","NetworkPolicy"),("API pod","TCP 8080")],
 "network-after.txt"),
("Registry architecture","Local image supply chain",
 [("Hardened build","Non-root image"),("Registry","localhost:5001"),("Kubernetes","Web and API")],
 "registry-catalog.json"),
("Identity architecture","Certificate-based access",
 [("Alice","Client certificate"),("API server","Authentication"),("RBAC","Shop viewer")],
 "rbac-validation.txt"),
("Secret protection architecture","Encryption at rest",
 [("API server","Secret request"),("AES-CBC","Encryption provider"),("etcd","Encrypted storage")],
 "etcd-after.txt"),
("Admission architecture","Layered admission controls",
 [("Pod request","API server"),("PSA","Restricted"),("Kyverno","Image policies"),("Gatekeeper","Ownership")],
 "kyverno-policies.txt; gatekeeper-audit.json"),
("Runtime architecture","Modern eBPF monitoring",
 [("Containers","Process events"),("Kernel","Modern eBPF"),("Falco","Security alerts")],
 "falco-alerts.txt"),
("Audit architecture","Selective API event recording",
 [("API request","Authenticated user"),("Audit policy","Selective levels"),("Audit log","Rotated files")],
 "audit-final-flags.txt")
]

for i,(title,sub,items,src) in enumerate(architectures,1):
    flow("architecture",i,title,sub,items,src)

# 09-16: Measured analytics
bars(9,"CIS passed controls","Measured benchmark improvement",
 [("Baseline",before[0],BLUE),("Main hardening",after[0],BLUE),("Final",final[0],GREEN)],
 "bench-before.txt; bench-after.txt; bench-challenge-final.txt")

bars(10,"CIS failed controls","Reduction in benchmark failures",
 [("Baseline",before[1],RED),("Main hardening",after[1],AMBER),("Final",final[1],AMBER)],
 "Original kube-bench reports")

bars(11,"CIS warnings","Warning comparison",
 [("Baseline",before[2],AMBER),("Main hardening",after[2],AMBER),("Final",final[2],AMBER)],
 "Original kube-bench reports")

bars(12,"Final CIS distribution","Unmodified scanner results",
 [("Passed",final[0],GREEN),("Failed",final[1],RED),("Warnings",final[2],AMBER)],
 "bench-challenge-final.txt")

bars(13,"High severity vulnerabilities","OS package scan comparison",
 [("Legacy nginx",old[0],RED),("Original web",web[0],AMBER),("Hardened image",candidate[0],GREEN)],
 "Trivy JSON reports")

bars(14,"Critical vulnerabilities","OS package scan comparison",
 [("Legacy nginx",old[1],RED),("Original web",web[1],AMBER),("Hardened image",candidate[1],GREEN)],
 "Trivy JSON reports")

bars(15,"Image vulnerability totals","HIGH and CRITICAL findings",
 [("Legacy nginx",sum(old),RED),("Original web",sum(web),AMBER),("Hardened image",sum(candidate),GREEN)],
 "Trivy JSON reports")

bars(16,"Original validator recovery","Genuine validation results",
 [("Initial passed",26,BLUE),("Final passed",30,GREEN),("Initial failed",4,RED),("Final failed",0,GREEN)],
 "validation-original.txt; validation-final.txt")

# 17-24: Security controls
security=[
("RBAC assurance","Least-privilege authorization",
 [("Alice list pods","ALLOWED","Shop namespace"),
  ("Alice read secrets","DENIED","HTTP 403"),
  ("Alice pod exec","DENIED","RBAC restriction"),
  ("System namespace","DENIED","Cross-namespace access")],
 "rbac-validation.txt"),
("Encryption assurance","Secret protection verified",
 [("Encryption","AES-CBC","Provider key1"),
  ("Stored data","ENCRYPTED","Verified etcd prefix"),
  ("Plaintext password","ABSENT","Raw storage test"),
  ("Authorized access","PASS","API decryption verified")],
 "etcd-after.txt; secret-api-verification.txt"),
("Image signing","Repository-specific signature checks",
 [("Web signature","VERIFIED","Cosign public key"),
  ("API signature","VERIFIED","Cosign public key"),
  ("Unsigned API test","REJECTED","Before signing"),
  ("Transparency log","LAB EXCEPTION","Offline lab verification")],
 "cosign-web-final-verification.json; cosign-api-final-verification.json"),
("Pod security","Restricted workload configuration",
 [("Runtime UID","101","Non-root nginx"),
  ("Root filesystem","READ ONLY","Write test rejected"),
  ("Capabilities","DROP ALL","Container security context"),
  ("Service token","DISABLED","Automount false")],
 "runtime-hardening.txt"),
("Network segmentation","Final connectivity matrix",
 [("Web to API","ALLOWED","TCP 8080"),
  ("Rogue to API","BLOCKED","Same namespace"),
  ("Outsider to API","BLOCKED","Cross namespace"),
  ("Cluster DNS","ALLOWED","TCP and UDP 53")],
 "network-after.txt; network-dns.txt"),
("Kyverno enforcement","Image admission tests",
 [("Foreign registry","DENIED","Registry restriction"),
  ("Latest tag","DENIED","Mutable tag policy"),
  ("Untagged image","DENIED","Explicit tag required"),
  ("Approved image","ALLOWED","Server dry run")],
 "kyverno rejection and acceptance evidence"),
("Gatekeeper governance","Namespace ownership enforcement",
 [("Unlabelled namespace","DENIED","Owner required"),
  ("Labelled namespace","ALLOWED","Server dry run"),
  ("Audit violations","0","After ownership labelling"),
  ("Controllers","2 / 2","Available")],
 "gatekeeper-audit.json; gatekeeper-rejection.txt"),
("Falco runtime detection","Observed security events",
 [("Interactive shell","DETECTED","Container shell event"),
  ("Network utility","DETECTED","Custom shop rule"),
  ("Sensitive file","DETECTED","Kubernetes metadata incomplete"),
  ("Falco nodes","2 / 2","Running")],
 "falco-alerts.txt; falco-pods.txt")
]

for i,(title,sub,items,src) in enumerate(security,17):
    cards("security",i,title,sub,items,src)

# 25-30: Executive summaries
summaries=[
("Audit challenge","Functional audit verification",
 [("Alice denial","HTTP 403","Metadata event"),
  ("Admin exec","RECORDED","RequestResponse"),
  ("Secret bodies","EXCLUDED","Sensitive logging protection"),
  ("ConfigMap bodies","EXCLUDED","Metadata only")],
 "audit-secret-denial.jsonl; audit-exec-events.jsonl"),
("Audit retention","Exact lab configuration",
 [("Retention","7 DAYS","Scanner default: 30 days"),
  ("Backups","3","Scanner default: 10"),
  ("Log size","50 MB","Scanner default: 100 MB"),
  ("Profiling","DISABLED","CIS 1.2.16 passed")],
 "audit-final-flags.txt; cis-audit-exceptions.md"),
("Security service health","Final observed deployment status",
 [("Kubernetes nodes","2 / 2","Ready"),
  ("Kyverno","4 / 4","Available"),
  ("Gatekeeper","2 / 2","Available"),
  ("Falco","2 / 2","Running")],
 "Final challenge verification"),
("Security improvement","Measured outcomes",
 [("CIS failures reduced",f"{(before[1]-final[1])/before[1]*100:.1f}%","Baseline to final"),
  ("Hardened critical CVEs",str(candidate[1]),"OS package scan"),
  ("Hardened high CVEs",str(candidate[0]),"OS package scan"),
  ("Original validator","30 / 30","All checks passed")],
 "Benchmark, Trivy and validation evidence"),
("Compliance limitations","Transparent assurance reporting",
 [("CIS remaining failures",str(final[1]),"Includes 3 audit threshold exceptions"),
  ("CIS warnings",str(final[2]),"Further review required"),
  ("Falco version","0.45.2","Compatibility upgrade"),
  ("Trivy scope","OS PACKAGES","Not a full dependency scan")],
 "Benchmark reports; Falco startup evidence"),
("Project completion","ShopFast security engineering",
 [("Main tasks","8 / 8","Implemented"),
  ("Functional challenge","COMPLETE","Audit evidence verified"),
  ("Original validator","100%","30 passed; zero failed"),
  ("Author",AUTHOR,"Security engineering portfolio")],
 "validation-final.txt; challenge evidence")
]

for i,(title,sub,items,src) in enumerate(summaries,25):
    cards("summary",i,title,sub,items,src)

files=list(P.rglob("*.svg"))
assert len(files)==30, len(files)
print(f"\nPASS: {len(files)} portfolio graphics generated")
