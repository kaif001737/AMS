import json
import os
import random
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import requests
from flask import Flask, jsonify, render_template, request

# ==============================================================================
# GEMINI API CONFIGURATION
# ------------------------------------------------------------------------------
# Option 1 (Recommended): Set the GEMINI_API_KEY environment variable before
#   running Flask:
#     PowerShell: $env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
#     Bash:       export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
# Option 2: Paste your Gemini API key directly between the quotes below.
# Option 3: Enter your key temporarily inside the chatbot settings drawer in UI.
# ==============================================================================
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AQ.Ab8RN6KEYHL_P9yUAjxaFE3ek2HjEic22p1C5gqqL3i4GqtOkQ").strip()
GEMINI_MODELS = ("gemini-2.5-flash", "gemini-2.0-flash")

app = Flask(__name__)

# In-memory store for admission enquiries (keeps root workspace clean with zero extra files)
ADMISSION_ENQUIRIES: List[Dict[str, str]] = []

COLLEGE_DATA: Dict[str, Any] = {
    "name": "AMS College of Engineering",
    "official_name": "Aalim Muhammed Salegh College of Engineering",
    "short_name": "AMSCE",
    "established": 2000,
    "trust": {
        "name": "Aalim Muhammed Salegh Trust",
        "founded": 1990,
        "founder": "Alhaj Dr. S.M. Shaik Nurddin",
    },
    "status": "Autonomous Institution | Muslim Minority Institution | UGC 2(f)",
    "affiliation": "Anna University, Chennai",
    "approval": "AICTE, New Delhi",
    "accreditations": {
        "naac": "NAAC Accredited with 'A' Grade (CGPA 3.05 / 4.00)",
        "nba": "NBA Accredited UG Programs (CSE & ECE)",
        "autonomous": "Conferred Autonomous Status",
        "ugc": "Recognized under Section 2(f) of the UGC Act",
    },
    "tnea_code": "1101",
    "admission_cycle": "2026–27",
    "website": "https://aalimec.ac.in",
    "contact": {
        "address": "Muthapudupet, Avadi, IAF, Chennai – 600 055, Tamil Nadu, India",
        "phones": ["+91 94447 65128", "+91 44 2684 2627"],
        "admission_email": "enquiry@aalimec.ac.in",
        "general_email": "info@aalimec.ac.in",
        "office_hours": "Monday – Saturday, 8:30 AM – 4:30 PM IST",
    },
    "leadership": [
        {
            "role": "Founder",
            "name": "Alhaj Dr. S.M. Shaik Nurddin",
            "note": "Established Aalim Muhammed Salegh Trust in 1990 to advance accessible technical and moral education.",
        },
        {
            "role": "Chairperson",
            "name": "Hajiyani S.S. Haseeba",
            "note": "Guides institutional governance, student welfare initiatives, and strategic growth across the trust.",
        },
        {
            "role": "Secretary & Correspondent",
            "name": "Mr. H. Mohamed Salegh",
            "note": "Steers campus modernization, industry partnerships, and autonomous academic excellence.",
        },
        {
            "role": "Principal",
            "name": "Dr. K.G. Parthiban",
            "note": "Leads academic quality, research culture, NAAC/NBA benchmarks, and student outcomes.",
        },
    ],
    "vision": (
        "To emerge as a premier institution by imparting high-quality technical education, "
        "fostering research, nurturing innovative thinking, and instilling professional ethics "
        "to serve global and societal needs."
    ),
    "mission": [
        "Provide state-of-the-art infrastructure and dynamic teaching-learning environments.",
        "Bridge the gap between industry and academia through rigorous training, skill development, and active collaborations.",
        "Shape engineering graduates into socially responsible professionals with high standards of ethics, leadership, and integrity.",
    ],
    "metrics": [
        {"value": 25, "suffix": "+", "decimals": 0, "label": "Years of Academic Legacy"},
        {"value": 3.05, "suffix": "", "decimals": 2, "label": "NAAC 'A' Grade CGPA"},
        {"value": 10, "suffix": "", "decimals": 0, "label": "UG & PG Programs"},
        {"value": 12, "suffix": " LPA", "decimals": 0, "label": "Highest Package Offer"},
        {"value": 1101, "suffix": "", "decimals": 0, "label": "TNEA Counselling Code"},
    ],
    "programs": [
        {
            "id": "cse",
            "degree": "B.E.",
            "name": "B.E. Computer Science and Engineering (CSE)",
            "short": "Computer Science & Engineering",
            "category": "computing",
            "duration": "4 Years",
            "accreditation": "NBA Accredited",
            "summary": "Core computing foundations paired with cloud engineering, cybersecurity, and scalable software architecture.",
            "highlights": ["Full-Stack", "Cloud Systems", "Cybersecurity", "DSA"],
        },
        {
            "id": "aids",
            "degree": "B.Tech.",
            "name": "B.Tech. Artificial Intelligence and Data Science (AI & DS)",
            "short": "AI & Data Science",
            "category": "computing",
            "duration": "4 Years",
            "accreditation": "High-Demand Tech",
            "summary": "Statistical modeling, deep learning, big-data pipelines, and applied generative AI engineering.",
            "highlights": ["Deep Learning", "Big Data", "Analytics", "Generative AI"],
        },
        {
            "id": "aiml",
            "degree": "B.E.",
            "name": "B.E. CSE (Artificial Intelligence & Machine Learning)",
            "short": "CSE (AI & ML)",
            "category": "computing",
            "duration": "4 Years",
            "accreditation": "Emerging Specialization",
            "summary": "Computer science core fused with neural networks, computer vision, NLP, and production MLOps.",
            "highlights": ["Neural Networks", "Computer Vision", "MLOps", "NLP"],
        },
        {
            "id": "csbs",
            "degree": "B.Tech.",
            "name": "B.Tech. Computer Science and Business Systems (CSBS)",
            "short": "CS & Business Systems",
            "category": "computing",
            "duration": "4 Years",
            "accreditation": "Industry-Aligned",
            "summary": "Blends enterprise computing, software design, business analytics, and product engineering readiness.",
            "highlights": ["Enterprise Tech", "Business Analytics", "FinTech", "Product Design"],
        },
        {
            "id": "it",
            "degree": "B.Tech.",
            "name": "B.Tech. Information Technology (IT)",
            "short": "Information Technology",
            "category": "computing",
            "duration": "4 Years",
            "accreditation": "Anna University",
            "summary": "Web engineering, DevOps automation, cloud networks, and modern enterprise application development.",
            "highlights": ["Web Engineering", "DevOps", "Data Engineering", "Networking"],
        },
        {
            "id": "ece",
            "degree": "B.E.",
            "name": "B.E. Electronics and Communication Engineering (ECE)",
            "short": "Electronics & Communication",
            "category": "core",
            "duration": "4 Years",
            "accreditation": "NBA Accredited",
            "summary": "VLSI chip design, embedded systems, IoT hardware, signal processing, and next-gen 5G wireless.",
            "highlights": ["VLSI Design", "Embedded & IoT", "5G Comms", "Signal Processing"],
        },
        {
            "id": "eee",
            "degree": "B.E.",
            "name": "B.E. Electrical and Electronics Engineering (EEE)",
            "short": "Electrical & Electronics",
            "category": "core",
            "duration": "4 Years",
            "accreditation": "Anna University",
            "summary": "Smart power grids, electric vehicle drivetrains, industrial automation, and renewable energy systems.",
            "highlights": ["EV Technology", "Smart Grids", "Power Systems", "Automation"],
        },
        {
            "id": "mech",
            "degree": "B.E.",
            "name": "B.E. Mechanical Engineering",
            "short": "Mechanical Engineering",
            "category": "core",
            "duration": "4 Years",
            "accreditation": "Anna University",
            "summary": "CAD/CAM product design, industrial robotics, thermal systems, and precision manufacturing.",
            "highlights": ["CAD / CAM", "Robotics", "Thermal Engg", "Manufacturing"],
        },
        {
            "id": "civil",
            "degree": "B.E.",
            "name": "B.E. Civil Engineering",
            "short": "Civil Engineering",
            "category": "core",
            "duration": "4 Years",
            "accreditation": "Anna University",
            "summary": "Structural design, sustainable concrete technology, smart urban infrastructure, and GIS surveying.",
            "highlights": ["Structural Design", "Green Buildings", "Smart Infra", "GIS"],
        },
        {
            "id": "mca",
            "degree": "PG",
            "name": "Master of Computer Applications (MCA)",
            "short": "Master of Computer Applications",
            "category": "pg",
            "duration": "2 Years",
            "accreditation": "TANCET Entry",
            "summary": "Postgraduate mastery in enterprise software engineering, cloud architecture, and intelligent systems.",
            "highlights": ["Enterprise Apps", "Cloud Native", "AI Systems", "2-Year PG"],
        },
    ],
    "admissions": {
        "steps": [
            {
                "step": "01",
                "title": "Check Eligibility & Pathway",
                "desc": "Verify 10+2 PCM scores for B.E./B.Tech, Diploma/B.Sc eligibility for Lateral Entry, or TANCET qualification for MCA.",
            },
            {
                "step": "02",
                "title": "Apply via TNEA Code 1101 or Direct",
                "desc": "Select Aalim Muhammed Salegh College of Engineering (Code: 1101) in TNEA counselling or submit an enquiry for Management Quota.",
            },
            {
                "step": "03",
                "title": "Document Verification & Counselling",
                "desc": "Present academic transcripts, transfer/community certificates, and allotment order at our Avadi campus Admissions Office.",
            },
            {
                "step": "04",
                "title": "Enrollment, Scholarships & Orientation",
                "desc": "Complete fee/scholarship processing (including First Graduate & Govt schemes) and join the Induction Program.",
            },
        ],
        "pathways": {
            "ug": {
                "title": "B.E. / B.Tech. First-Year Admission (4 Years)",
                "entry": "TNEA Single-Window Counselling (Code: 1101) & Management Quota",
                "eligibility": "Passed 10+2 (HSC / CBSE / ISC or equivalent) with Physics, Chemistry, and Mathematics meeting Anna University & Tamil Nadu state norms.",
                "documents": [
                    "10th & 12th Mark Sheets",
                    "Transfer Certificate (TC) & Conduct Certificate",
                    "Community Certificate (if applicable)",
                    "TNEA Allotment Order (for Government Quota)",
                    "First Graduate Certificate (if claiming fee concession)",
                    "Aadhaar Copy & Passport-size Photographs",
                ],
            },
            "lateral": {
                "title": "B.E. / B.Tech. Lateral Entry (Direct 2nd Year)",
                "entry": "Tamil Nadu Lateral Entry Counselling & Direct Admission",
                "eligibility": "3-Year Engineering Diploma in relevant branch or B.Sc. graduate with Mathematics at 10+2 or degree level per DOTE / Anna University norms.",
                "documents": [
                    "10th Mark Sheet & Diploma / B.Sc. Consolidated Mark Sheets",
                    "Provisional / Degree Certificate",
                    "Transfer Certificate & Migration Certificate (if applicable)",
                    "Community & Nativity Certificates",
                    "Passport-size Photographs & Aadhaar Copy",
                ],
            },
            "pg": {
                "title": "Master of Computer Applications — MCA (2 Years)",
                "entry": "TANCET Counselling & Direct Management Admission",
                "eligibility": "Recognized Bachelor's degree (BCA, B.Sc. CS/IT, or degree with Mathematics at 10+2 / graduation level) with qualifying marks and valid TANCET score.",
                "documents": [
                    "TANCET Score Card & Hall Ticket",
                    "10th, 12th & UG Semester Mark Sheets",
                    "UG Provisional / Degree Certificate",
                    "Transfer Certificate & Community Certificate",
                    "Passport-size Photographs & Aadhaar Copy",
                ],
            },
        },
        "scholarships": [
            {
                "title": "Tamil Nadu First Graduate Scholarship",
                "tag": "State Govt Scheme",
                "desc": "Tuition fee concession facilitated through the Government of Tamil Nadu for students who are the first graduates in their family.",
            },
            {
                "title": "BC / MBC / SC / ST & Minority Welfare Scholarships",
                "tag": "Govt Welfare Support",
                "desc": "Dedicated institutional scholarship cell assists eligible students with state and central minority & community welfare scholarships.",
            },
            {
                "title": "Institutional Merit & Cut-off Assistance",
                "tag": "Academic Excellence",
                "desc": "Merit-based fee concessions and recognition extended to high-achieving students based on 12th cut-off marks and semester GPAs.",
            },
        ],
    },
    "placements": {
        "highest_package": "₹8.3 – ₹12 LPA",
        "average_range": "₹3.0 – ₹5.5 LPA",
        "pillars": [
            {
                "title": "Aptitude & Coding Bootcamps",
                "desc": "Structured semester-wise training in Data Structures, Algorithms, Python/Java, and quantitative aptitude.",
            },
            {
                "title": "Soft Skills & Mock Drives",
                "desc": "Communication labs, group discussions, resume clinics, and technical panel mock interviews with industry mentors.",
            },
            {
                "title": "Industry MoUs & Internships",
                "desc": "Hands-on workshops, certification tracks, and summer internships bridging classroom theory and enterprise deployment.",
            },
        ],
        "recruiters": [
            "TCS",
            "Cognizant (CTS)",
            "Infosys",
            "Wipro",
            "Tech Mahindra",
            "Mindtree",
            "Movate Technologies",
            "Kaar Technologies",
            "Larsen & Toubro (L&T)",
            "Blue Star",
            "Johnson Lifts",
            "Everstage",
            "Rialto Enterprises",
        ],
    },
    "facilities": [
        {
            "title": "Departmental Labs & AI Centres",
            "tag": "Academic Infrastructure",
            "desc": "Dedicated computing suites, VLSI & embedded labs, CAD/CAM workshops, and high-speed campus networking.",
        },
        {
            "title": "Central & Digital Library",
            "tag": "Knowledge Hub",
            "desc": "Extensive collection of engineering textbooks, national/international journals, e-resources, and quiet reading zones.",
        },
        {
            "title": "Separate Boys & Girls Hostels",
            "tag": "On-Campus Residential",
            "desc": "Secure, furnished hostels with 24/7 water & power backup, Wi-Fi, hygienic mess dining, and study rooms.",
        },
        {
            "title": "Chennai-Wide Bus Fleet",
            "tag": "Campus Transport",
            "desc": "Comprehensive fleet of college buses connecting major localities across Chennai city and surrounding suburbs.",
        },
        {
            "title": "Auditorium & Seminar Halls",
            "tag": "Events & Symposia",
            "desc": "Air-conditioned seminar halls and spacious auditoriums for national conferences, hackathons, and cultural fests.",
        },
        {
            "title": "Sports, Gym & Healthcare",
            "tag": "Student Wellbeing",
            "desc": "Cricket, football, and basketball grounds, fitness gymnasium, hygienic cafeteria, and on-campus medical care.",
        },
    ],
}

PAGE_SECTIONS_GUIDE = {
    "#hero": "Hero banner with Admissions 2026–27 spotlight, TNEA Code 1101, and quick enquiry launch.",
    "#about": "About AMSCE, heritage since 2000, Aalim Muhammed Salegh Trust (1990), Vision, Mission, and Leadership.",
    "#programs": "Interactive filterable catalog of all 10 UG (B.E./B.Tech) and PG (MCA) programs.",
    "#admissions": "4-step Admission Process, Eligibility Tabs (UG, Lateral Entry, MCA), Scholarships, and the Official Admission Enquiry Form.",
    "#placements": "Training & Placement Cell highlights, ₹8.3–12 LPA highest packages, and top recruiters marquee.",
    "#campus": "Campus Life, Labs, Central Library, Hostels, Chennai Bus Fleet, Sports & Healthcare.",
    "#contact": "Avadi Chennai campus address, phone numbers, emails, and interactive location map.",
}


def build_system_instruction() -> str:
    """Build grounded system instructions for Gemini from COLLEGE_DATA."""
    programs_text = "\n".join(
        f"- {p['name']} ({p['duration']}, {p['accreditation']}): {p['summary']}"
        for p in COLLEGE_DATA["programs"]
    )
    sections_text = "\n".join(
        f"- {sec}: {desc}" for sec, desc in PAGE_SECTIONS_GUIDE.items()
    )
    return (
        "You are the official AI Admissions & Campus Assistant for "
        f"{COLLEGE_DATA['official_name']} (commonly known as {COLLEGE_DATA['name']} / {COLLEGE_DATA['short_name']}), "
        "located in Muthapudupet, Avadi, IAF, Chennai – 600 055, Tamil Nadu, India.\n\n"
        "Answer student, parent, and visitor questions accurately, warmly, and concisely using the official college data "
        "and landing page section guide below. Format answers cleanly with short bullet points and bold labels where helpful. "
        "If someone asks for exact current-year tuition fee amounts or exact intake numbers not listed here, transparently "
        "state that exact fee structures and sanctioned seat counts should be confirmed directly with the Admissions Office "
        f"at {COLLEGE_DATA['contact']['admission_email']} or {COLLEGE_DATA['contact']['phones'][0]}.\n\n"
        f"INSTITUTIONAL FACTS:\n"
        f"- Established: {COLLEGE_DATA['established']} under {COLLEGE_DATA['trust']['name']} (founded {COLLEGE_DATA['trust']['founded']} by {COLLEGE_DATA['trust']['founder']})\n"
        f"- Status: {COLLEGE_DATA['status']}\n"
        f"- Affiliation & Approval: {COLLEGE_DATA['affiliation']} | {COLLEGE_DATA['approval']}\n"
        f"- NAAC: {COLLEGE_DATA['accreditations']['naac']}\n"
        f"- NBA: {COLLEGE_DATA['accreditations']['nba']}\n"
        f"- TNEA Counselling Code: {COLLEGE_DATA['tnea_code']}\n"
        f"- Leadership: Founder {COLLEGE_DATA['leadership'][0]['name']}, Chairperson {COLLEGE_DATA['leadership'][1]['name']}, "
        f"Secretary & Correspondent {COLLEGE_DATA['leadership'][2]['name']}, Principal {COLLEGE_DATA['leadership'][3]['name']}\n"
        f"- Website: {COLLEGE_DATA['website']}\n"
        f"- Admissions Email: {COLLEGE_DATA['contact']['admission_email']} | General Email: {COLLEGE_DATA['contact']['general_email']}\n"
        f"- Phones: {', '.join(COLLEGE_DATA['contact']['phones'])}\n\n"
        f"PROGRAMS OFFERED:\n{programs_text}\n\n"
        f"ADMISSIONS & SCHOLARSHIPS:\n"
        f"- UG Entry: TNEA Single-Window Counselling (Code {COLLEGE_DATA['tnea_code']}) and Management Quota.\n"
        f"- Lateral Entry: Direct 2nd-year entry for Diploma / B.Sc. graduates.\n"
        f"- PG MCA Entry: Valid TANCET score / Counselling & Direct admission.\n"
        f"- Scholarships: Tamil Nadu First Graduate Scholarship, Govt BC/MBC/SC/ST & Minority Welfare Scholarships, and Institutional Merit concessions.\n\n"
        f"PLACEMENTS:\n"
        f"- Highest Package: {COLLEGE_DATA['placements']['highest_package']} | Typical Entry Package: {COLLEGE_DATA['placements']['average_range']}\n"
        f"- Top Recruiters: {', '.join(COLLEGE_DATA['placements']['recruiters'])}\n\n"
        f"FACILITIES:\n"
        f"- Separate Boys & Girls Hostels (Wi-Fi, 24/7 water, power backup, mess), Chennai-wide college bus fleet, "
        "Central & Digital Library, modern labs, AC seminar halls & auditorium, sports grounds, gym, cafeteria, and medical care.\n\n"
        f"LANDING PAGE SECTIONS (when users ask where to find things on this page):\n{sections_text}"
    )


def call_gemini_api(
    message: str, history: List[Dict[str, str]], api_key: str
) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """Call Google Gemini REST API. Returns (reply, model_used, error_message)."""
    contents: List[Dict[str, Any]] = []
    for turn in history[-8:]:
        role = turn.get("role", "user")
        text = str(turn.get("text", "")).strip()
        if not text:
            continue
        gemini_role = "model" if role in ("model", "assistant", "bot") else "user"
        contents.append({"role": gemini_role, "parts": [{"text": text}]})

    contents.append({"role": "user", "parts": [{"text": message}]})

    payload = {
        "systemInstruction": {"parts": [{"text": build_system_instruction()}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 512,
        },
    }

    if api_key.startswith("AQ."):
        endpoint_bases = (
            "https://aiplatform.googleapis.com/v1/publishers/google/models",
            "https://generativelanguage.googleapis.com/v1beta/models",
        )
    else:
        endpoint_bases = (
            "https://generativelanguage.googleapis.com/v1beta/models",
            "https://aiplatform.googleapis.com/v1/publishers/google/models",
        )

    last_error = "Unable to reach Gemini API."
    for base_url in endpoint_bases:
        for model_name in GEMINI_MODELS:
            url = f"{base_url}/{model_name}:generateContent?key={api_key}"
            try:
                resp = requests.post(url, json=payload, timeout=18)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates") or []
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        text_out = "".join(p.get("text", "") for p in parts).strip()
                        if text_out:
                            return text_out, model_name, None
                    last_error = "Gemini returned an empty response."
                elif resp.status_code in (400, 401, 403):
                    try:
                        err_msg = resp.json().get("error", {}).get("message", "Invalid or unauthorized API key.")
                    except ValueError:
                        err_msg = "Invalid or unauthorized API key."
                    last_error = err_msg
                    break
                elif resp.status_code == 404:
                    last_error = f"Model {model_name} unavailable, trying fallback."
                    continue
                else:
                    last_error = f"Gemini API returned status {resp.status_code}."
            except requests.RequestException:
                last_error = "Network timeout while contacting Gemini API."

    return None, None, last_error


def local_knowledge_reply(message: str) -> str:
    """Grounded deterministic fallback responder when Gemini API key is not configured."""
    q = message.lower().strip()

    if any(w in q for w in ("hello", "hi", "hey", "good morning", "good evening", "namaste", "salam")):
        return (
            "Welcome to **AMS College of Engineering** (Aalim Muhammed Salegh College of Engineering, Est. 2000)! "
            "I can help you with:\n"
            "- **Admissions & TNEA Code (1101)**\n"
            "- **10 UG & PG Engineering Programs**\n"
            "- **Placements, Packages & Recruiters**\n"
            "- **Scholarships, Hostels & Chennai Bus Routes**\n\n"
            "What would you like to know today?"
        )

    if any(w in q for w in ("tnea", "code", "admission", "apply", "eligibility", "enroll", "intake", "join", "lateral", "tancet")):
        return (
            "**Admissions 2026–27 at AMS College of Engineering:**\n"
            "- **TNEA Counselling Code:** **1101**\n"
            "- **B.E. / B.Tech. (4 Years):** Via TNEA Single-Window Counselling or Management Quota (10+2 with Physics, Chemistry & Mathematics).\n"
            "- **Lateral Entry (2nd Year):** Open to 3-year Engineering Diploma & eligible B.Sc. graduates.\n"
            "- **MCA (2 Years PG):** Through **TANCET** counselling or direct admission.\n\n"
            "You can submit your application right away in the **Official Admission Enquiry Form** under the **Admissions** section on this page, "
            "or email **enquiry@aalimec.ac.in** / call **+91 94447 65128**."
        )

    if any(w in q for w in ("course", "program", "branch", "department", "degree", "cse", "aids", "ai", "ece", "eee", "mech", "civil", "mca", "csbs", "it")):
        return (
            "**Programs Offered at AMSCE (Affiliated to Anna University & AICTE Approved):**\n"
            "- **Computing & AI:** B.E. CSE *(NBA Accredited)*, B.Tech. AI & Data Science, B.E. CSE (AI & ML), B.Tech. CSBS, B.Tech. IT\n"
            "- **Core Engineering:** B.E. ECE *(NBA Accredited)*, B.E. EEE, B.E. Mechanical Engineering, B.E. Civil Engineering\n"
            "- **Postgraduate:** Master of Computer Applications (MCA — 2 Years)\n\n"
            "Scroll to the **Programs** section on this page to filter by category and click **Apply for this Program** on any card!"
        )

    if any(w in q for w in ("placement", "package", "salary", "lpa", "recruiter", "company", "companies", "job", "intern", "training")):
        return (
            "**Placements & Career Launchpad at AMSCE:**\n"
            "- **Highest Package:** **₹8.3 – ₹12 LPA** in recent placement cycles\n"
            "- **Typical Entry Packages:** **₹3.0 – ₹5.5 LPA**\n"
            "- **Top Recruiters:** TCS, Cognizant (CTS), Infosys, Wipro, Tech Mahindra, Mindtree, Movate Technologies, Kaar Technologies, L&T, Blue Star, Johnson Lifts, Everstage, and Rialto Enterprises.\n"
            "- **Training & Placement Cell:** Runs coding & DSA bootcamps, aptitude training, mock interviews, and industry MoUs."
        )

    if any(w in q for w in ("scholarship", "fee", "fees", "concession", "first graduate", "financial")):
        return (
            "**Scholarships & Financial Assistance:**\n"
            "- **Tamil Nadu First Graduate Scholarship:** State tuition fee concession for first-generation graduates.\n"
            "- **Govt Welfare Scholarships:** BC / MBC / SC / ST and Minority Welfare scholarships facilitated by our scholarship cell.\n"
            "- **Institutional Merit Assistance:** Concessions based on 12th cut-off marks and academic performance.\n\n"
            "For exact semester fee schedules, please contact the Admissions Office at **enquiry@aalimec.ac.in** or **+91 94447 65128**."
        )

    if any(w in q for w in ("hostel", "bus", "transport", "facility", "facilities", "library", "lab", "canteen", "sports", "gym", "campus")):
        return (
            "**Campus Facilities at AMSCE (Avadi, Chennai):**\n"
            "- **Hostels:** Separate, secure on-campus Boys & Girls hostels with Wi-Fi, 24/7 water, power backup, and hygienic mess.\n"
            "- **Transport:** Extensive college bus fleet covering major areas across Chennai and suburbs.\n"
            "- **Academics & Wellbeing:** Central & Digital Library, modern departmental & AI labs, AC seminar halls, auditorium, sports grounds, gym, cafeteria, and medical care."
        )

    if any(w in q for w in ("naac", "nba", "autonomous", "affiliation", "anna university", "aicte", "accreditation", "trust", "founder", "principal", "leadership")):
        return (
            "**Accreditations & Leadership:**\n"
            "- **Status:** **Autonomous Institution** (UGC 2(f)), approved by **AICTE** and affiliated to **Anna University, Chennai**.\n"
            "- **NAAC Grade:** Accredited with **'A' Grade (CGPA 3.05 / 4.00)**.\n"
            "- **NBA:** Accredited UG programs including CSE and ECE.\n"
            "- **Trust & Leadership:** Founded by **Alhaj Dr. S.M. Shaik Nurddin** (Aalim Muhammed Salegh Trust, 1990); Chairperson **Hajiyani S.S. Haseeba**; "
            "Secretary & Correspondent **Mr. H. Mohamed Salegh**; Principal **Dr. K.G. Parthiban**."
        )

    if any(w in q for w in ("where", "location", "address", "contact", "phone", "email", "map", "avadi", "chennai", "website")):
        return (
            "**Contact & Campus Location:**\n"
            "- **Address:** Aalim Muhammed Salegh College of Engineering, Muthapudupet, Avadi, IAF, Chennai – 600 055, Tamil Nadu.\n"
            "- **Phone:** +91 94447 65128 / +91 44 2684 2627\n"
            "- **Admissions Email:** enquiry@aalimec.ac.in\n"
            "- **General Email:** info@aalimec.ac.in\n"
            "- **Website:** https://aalimec.ac.in"
        )

    if any(w in q for w in ("page", "section", "navigate", "form", "where is", "how to use")):
        return (
            "**Landing Page Quick Guide:**\n"
            "- **About (`#about`):** College legacy, Vision & Mission, and Leadership.\n"
            "- **Programs (`#programs`):** Filter all 10 UG & PG courses and pre-fill the application form.\n"
            "- **Admissions (`#admissions`):** 4-step process, Eligibility tabs, Scholarships & the **Admission Enquiry Form**.\n"
            "- **Placements (`#placements`):** Package insights & recruiter marquee.\n"
            "- **Campus (`#campus`) & Contact (`#contact`):** Facilities showcase & Avadi campus map."
        )

    return (
        "I am the **AMS College of Engineering** Assistant! Here are quick facts:\n"
        "- **TNEA Counselling Code:** **1101** | **Autonomous** | **NAAC 'A' Grade (3.05 CGPA)**\n"
        "- **Programs:** 9 UG (CSE, AI & DS, AI & ML, CSBS, IT, ECE, EEE, Mech, Civil) + **MCA**\n"
        "- **Highest Package:** **₹8.3 – ₹12 LPA**\n"
        "- **Contact:** +91 94447 65128 | enquiry@aalimec.ac.in\n\n"
        "Ask me specifically about *admissions, courses, placements, hostels, transport, or scholarships*—or add your **Gemini API key** using the gear icon above for full conversational AI answers!"
    )


@app.route("/")
def index():
    """Render the official AMS College of Engineering landing page."""
    return render_template(
        "index.html",
        college=COLLEGE_DATA,
        has_server_key=bool(GEMINI_API_KEY),
    )


@app.route("/api/college-info", methods=["GET"])
def api_college_info():
    """Return structured official college metadata."""
    return jsonify(COLLEGE_DATA)


@app.route("/api/chat", methods=["POST"])
def api_chat():
    """Answer user questions using Gemini API when configured, or local grounded fallback."""
    payload = request.get_json(silent=True) or {}
    message = str(payload.get("message", "")).strip()
    history = payload.get("history") or []

    if not message:
        return jsonify({"error": "Please enter a question to ask the assistant."}), 400
    if len(message) > 1500:
        return jsonify({"error": "Message is too long. Please keep questions under 1500 characters."}), 400

    header_key = (request.headers.get("X-Gemini-Api-Key") or "").strip()
    effective_key = header_key or GEMINI_API_KEY

    if effective_key:
        reply, model_used, err_msg = call_gemini_api(message, history, effective_key)
        if reply:
            return jsonify(
                {
                    "reply": reply,
                    "mode": "gemini",
                    "model": model_used,
                    "error_hint": None,
                }
            )
        # Graceful fallback if Gemini key was invalid or unreachable
        fallback = local_knowledge_reply(message)
        return jsonify(
            {
                "reply": fallback,
                "mode": "fallback",
                "model": None,
                "error_hint": f"Gemini note: {err_msg} (answered via built-in college knowledge base).",
            }
        )

    return jsonify(
        {
            "reply": local_knowledge_reply(message),
            "mode": "fallback",
            "model": None,
            "error_hint": None,
        }
    )


@app.route("/api/admission-enquiry", methods=["POST"])
def api_admission_enquiry():
    """Validate and record an admission enquiry from the landing page form."""
    payload = request.get_json(silent=True) or {}

    full_name = str(payload.get("full_name", "")).strip()
    email = str(payload.get("email", "")).strip()
    phone = str(payload.get("phone", "")).strip()
    program = str(payload.get("program", "")).strip()
    entry_mode = str(payload.get("entry_mode", "")).strip()
    cutoff_or_score = str(payload.get("cutoff_or_score", "")).strip()
    city = str(payload.get("city", "")).strip()
    hostel_needed = bool(payload.get("hostel_needed", False))
    transport_needed = bool(payload.get("transport_needed", False))

    if len(full_name) < 2:
        return jsonify({"success": False, "error": "Please enter the applicant's full name."}), 400
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return jsonify({"success": False, "error": "Please enter a valid email address."}), 400
    digits = re.sub(r"\D", "", phone)
    if len(digits) < 10:
        return jsonify({"success": False, "error": "Please enter a valid 10-digit mobile number."}), 400
    if not program:
        return jsonify({"success": False, "error": "Please select a preferred program."}), 400
    if not entry_mode:
        return jsonify({"success": False, "error": "Please select an admission pathway."}), 400

    reference_id = f"AMS-2026-{random.randint(1000, 9999)}"
    record = {
        "reference_id": reference_id,
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "program": program,
        "entry_mode": entry_mode,
        "cutoff_or_score": cutoff_or_score,
        "city": city,
        "hostel_needed": str(hostel_needed),
        "transport_needed": str(transport_needed),
        "submitted_at": datetime.utcnow().isoformat() + "Z",
    }
    ADMISSION_ENQUIRIES.append(record)

    return jsonify(
        {
            "success": True,
            "reference_id": reference_id,
            "message": (
                f"Thank you, {full_name}! Your admission enquiry for {program} has been registered "
                f"under Reference ID {reference_id}. Our Admissions Cell (enquiry@aalimec.ac.in) will reach out shortly."
            ),
        }
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
