#!/usr/bin/env python3
"""
Enhanced Knowledge Base Generator
Creates comprehensive university admission data
"""

import json

# Create comprehensive knowledge base
enhanced_kb = {
    "dashboard_summary": {
        "admission_deadlines": {
            "academic_year_2025_26": {
                "cap_round_1": "July 15, 2025",
                "cap_round_2": "July 25, 2025",
                "cap_round_3": "August 5, 2025",
                "institute_level": "August 10-20, 2025",
                "spot_admission": "August 25, 2025"
            }
        },
        "requirements": {
            "undergraduate": {
                "hsc_pcm": "50% Aggregate (45% for reserved)",
                "entrance_exams": "MHT-CET / JEE Main / BITSAT"
            },
            "postgraduate": {
                "bachelor_degree": "55% Aggregate",
                "entrance_exams": "GATE / PGCET"
            },
            "international": {
                "eligibility": "Equivalence Certificate + SAT/ACT"
            }
        },
        "finances": {
            "tuition": {
                "btech_open": "₹1,30,000/year",
                "btech_reserved": "As per Govt. Norms",
                "mtech": "₹1,50,000/year",
                "phd": "₹50,000/year"
            },
            "scholarships": [
                {"name": "Merit Scholarship", "amount": "50% Tuition Waiver", "criteria": "Top 10% students"},
                {"name": "Sports Excellence", "amount": "₹50,000/year", "criteria": "State/National level"},
                {"name": "Research Grant", "amount": "₹25,000/year", "criteria": "Research publications"},
                {"name": "Need-based", "amount": "₹40,000/year", "criteria": "Family income < ₹3 LPA"}
            ]
        }
    },
    "intents": []
}

# Add all intents with expanded information
intents_data = [
    {
        "tag": "greeting",
        "patterns": ["Hi", "Hello", "Hey", "Good morning", "Good afternoon", "Good evening", "Namaste", "Hola", "नमस्ते", "हाय"],
        "responses": [
            "Hello! Welcome to TechVision Institute of Technology (TVIT). I'm your AI Admission Assistant. How can I help you today?",
            "Hi there! I'm here to guide you through admissions, courses, fees, placements, and campus life at TVIT. What would you like to know?"
        ]
    },
    {
        "tag": "about_university",
        "patterns": [
            "about", "about college", "about university", "tell me about TVIT",
            "university information", "college info", "introduction"
        ],
        "responses": [
            """**TechVision Institute of Technology (TVIT)**

🏛️ **Established**: 1998
📍 **Location**: IT Park Road, Hinjewadi Phase 1, Pune, Maharashtra
🎓 **Affiliation**: Savitribai Phule Pune University (SPPU)
⭐ **Accreditation**: NAAC A+ Grade, NBA Accredited
🏆 **Ranking**: Top 50 Engineering Colleges in Maharashtra

**Our Vision**: To be a globally recognized institution fostering innovation, research, and entrepreneurship.

**Key Highlights**:
- 50-acre green campus with modern infrastructure
- 95% placement record with top MNCs
- State-of-the-art laboratories and research centers
- 200+ expert faculty members
- Active industry collaborations with Google, Microsoft, Amazon
- Vibrant student community of 3000+ students
- ISO 9001:2015 certified

**We offer**:
- 6 B.Tech programs
- 4 M.Tech programs  
- PhD programs in all departments
- Professional certificate courses"""
        ]
    },
    {
        "tag": "courses_btech",
        "patterns": [
            "courses", "branches", "btech courses", "undergraduate programs",
            "what courses do you offer", "engineering branches", "streams available",
            "computer science", "IT", "mechanical", "electrical", "electronics", "AI", "data science"
        ],
        "responses": [
            """**B.Tech Programs at TVIT** (2025-26)

📚 **Available Branches**:

1. **Computer Science & Engineering (CSE)**
   - Intake: 120 seats
   - Focus: Software Development, Cloud Computing, Full Stack
   - Top Recruiter Package: ₹28 LPA (Amazon)

2. **Information Technology (IT)**
   - Intake: 60 seats
   - Focus: Web Technologies, Cybersecurity, DevOps
   - Average Package: ₹7.8 LPA

3. **Artificial Intelligence & Data Science (AIDS)**
   - Intake: 60 seats 🔥 *New & High Demand*
   - Focus: Machine Learning, Deep Learning, Big Data Analytics
   - Average Package: ₹9.2 LPA

4. **Electronics & Telecommunication (ENTC)**
   - Intake: 120 seats
   - Focus: IoT, Embedded Systems, VLSI Design
   - Average Package: ₹6.5 LPA

5. **Mechanical Engineering (MECH)**
   - Intake: 120 seats
   - Focus: Automation, Robotics, CAD/CAM
   - Average Package: ₹5.8 LPA

6. **Electrical Engineering (EE)**
   - Intake: 60 seats
   - Focus: Power Systems, Smart Grid, Renewable Energy
   - Average Package: ₹6.2 LPA

**Total Intake**: 540 seats/year

**All programs include**:
✅ Industry internships (mandatory)
✅ Live projects from companies
✅ International exchange programs
✅ Soft skills & aptitude training"""
        ]
    },
    {
        "tag": "eligibility_criteria",
        "patterns": [
            "eligibility", "admission requirements", "qualification needed",
            "how much percentage required", "minimum marks", "entrance exam",
            "MHT-CET", "JEE", "eligibility criteria"
        ],
        "responses": [
            """**B.Tech Eligibility Criteria (2025-26)**

📋 **Academic Requirements**:
1. **Education**: Passed 10+2 (HSC) or equivalent
2. **Subjects**: Physics & Mathematics (Compulsory) + Chemistry/Biology/Technical Vocational
3. **Minimum Marks**:
   - **Open Category**: 50% in PCM
   - **Reserved (SC/ST/OBC/SBC/EWS)**: 45% in PCM

🎯 **Entrance Exams** (Any ONE required):
- **MHT-CET** (Maharashtra students) - Preferred
- **JEE Main** (All India)
- **BITSAT** / **VITEEE** (Accepted)

📊 **Cutoff Trends** (MHT-CET Percentile):
- **CSE/IT/AIDS**: 85-95 percentile
- **ENTC**: 75-85 percentile
- **MECH/EE**: 65-75 percentile

**Direct Second Year** (Lateral Entry):
- Diploma in Engineering: 45% marks
- B.Sc. with Maths: 50% marks

**Age Limit**: No age limit for admissions

**Note**: Actual cutoffs vary based on CAP rounds. Reserved category students get relaxation as per government norms."""
        ]
    },
    {
        "tag": "admission_process",
        "patterns": [
            "admission process", "how to apply", "application procedure",
            "how to take admission", "admission steps", "enrollment process",
            "CAP round", "how to get admission"
        ],
        "responses": [
            """**Admission Process (2025-26)**

🔄 **Step-by-Step Guide**:

**STEP 1: Entrance Exam**
- Appear for MHT-CET / JEE Main
- Score above cutoff percentile

**STEP 2: CAP Registration**
📅 Typically starts in June
- Register on fe2025.mahacet.org (for MHT-CET)
- Fill preference form (college + branch choices)
- Upload required documents
- Pay registration fee: ₹1,000

**STEP 3: CAP Rounds**
- **Round 1**: Mid-July (Main allotment)
- **Round 2**: Late July (Vacant seats)
- **Round 3**: Early August (Final CAP)

**STEP 4: Seat Acceptance & Fee Payment**
✅ Accept allotted seat online
✅ Pay confirmation fee: ₹50,000
✅ Upload documents (verified online)
⏰ **Deadline**: Within 3 days of allotment

**STEP 5: Institute-Level Admission** (if CAP seats left)
📍 Visit TVIT campus
📅 August 10-20, 2025
📝 Direct document verification

**STEP 6: Join College**
- Attend orientation (late August)
- Complete remaining fee payment
- Receive student ID and materials

**📞 Helpline**: +91-98765-43210 (9 AM - 6 PM)
📧 **Email**: admissions@tvit.edu.in"""
        ]
    },
{
        "tag": "fees_structure",
        "patterns": [
            "fees", "tuition fees", "college fees", "how much fees",
            "cost of education", "fee structure", "annual fees", "semester fees",
            "hostel fees", "mess charges"
        ],
        "responses": [
            """**Fee Structure (2025-26)**

💰 **B.Tech Annual Fees**:

**Academic Fees**:
- Tuition Fee: ₹1,15,000
- Development Fee: ₹10,000
- Examination Fee: ₹3,000
- Library & Lab Fee: ₹2,000
**Total Academic**: **₹1,30,000/year**

**One-time Fees** (First Year):
- Admission Fee: ₹10,000
- Caution Deposit: ₹5,000 (Refundable)
- Uniform & ID: ₹3,000

**First Year Total**: **₹1,48,000**

**Hostel Fees** (Optional):
- Accommodation: ₹60,000/year
- Mess Charges: ₹35,000/year
- Electricity & Water: ₹8,000/year
- Wifi & Amenities: ₹5,000/year
**Total Hostel**: **₹1,08,000/year**

**Payment Options**:
✅ Installments allowed (2 per year)
✅ Government scholarships applicable
✅ Education loans available (Tie-up with SBI, HDFC, Axis)

**Fee Concessions**:
- Reserved Categories: As per Govt. norms
- EWS Category: ₹1,01,000/year
- Merit Scholarship: Up to 50% waiver

**Note**: Fees subject to minor changes as per State Government directives."""
        ]
    },
    {
        "tag": "scholarships",
        "patterns": [
            "scholarship", "financial aid", "fee waiver", "merit scholarship",
            "scholarship available", "how to get scholarship", "scholarship eligibility"
        ],
        "responses": [
            """**Scholarships at TVIT** (2025-26)

🏆 **Merit-Based Scholarships**:

1️⃣ **TVIT Excellence Award**
   - Eligibility: Top 10% in entrance exam
   - Amount: **50% tuition waiver** (₹57,500/year)
   - Renewable: Based on 8.5+ CGPA

2️⃣ **Academic Performer**
   - Eligibility: 9.0+ CGPA every semester
   - Amount: **₹25,000/year**

3️⃣ **Dr. APJ Abdul Kalam Research Grant**
   - For students with research publications
   - Amount: **₹25,000/year**

💪 **Sports & Extra-Curricular**:

4️⃣ **Sports Excellence**
   - State/National level players
   - Amount: **₹50,000/year + Free Hostel**

5️⃣ **Cultural Achievement**
   - National competitions winners
   - Amount: **₹15,000/year**

🆘 **Need-Based Scholarships**:

6️⃣ **EWS Scholarship**
   - Family income < ₹3 LPA
   - Amount: **₹40,000/year**

**Government Scholarships**:
- EBC/VJNT/OBC/SC/ST Students
- Minority Students (Central/State)
- Post-Matric Scholarships
- Rajarshi Shahu Maharaj Scholarship

**How to Apply**:
📝 Submit application during admission
📎 Attach income certificate, merit certificates
🔄 Automatic review by scholarship committee

**Contact**: scholarships@tvit.edu.in"""
        ]
    },
    {
        "tag": "placement_statistics",
        "patterns": [
            "placement", "placements", "job", "recruitment", "companies",
            "average package", "highest package", "placement record",
            "which companies visit", "placement statistics"
        ],
        "responses": [
            """**Placement Report 2024-25**

📈 **Overall Statistics**:
- **Placement Rate**: 95.3%
- **Students Placed**: 486 out of 510
- **Companies Visited**: 180+
- **Highest Package**: **₹28.5 LPA** (Amazon)
- **Average Package**: **₹7.5 LPA**
- **Median Package**: **₹6.8 LPA**

💼 **Top Recruiters 2024-25**:

**Tier 1** (10+ LPA):
🔹 Amazon - ₹28.5 LPA
🔹 Microsoft - ₹24 LPA
🔹 Goldman Sachs - ₹18 LPA
🔹 JP Morgan - ₹15 LPA
🔹 ZS Associates - ₹12 LPA

**Mass Recruiters**:
🔸 TCS - 120 offers
🔸 Infosys - 95 offers
🔸 Wipro - 80 offers
🔸 Cognizant - 65 offers
🔸 Capgemini - 55 offers

**Dream Companies** (visited recently):
✨ Google, Flipkart, PayPal, Oracle, Adobe, Atlassian

**Branch-wise Average**:
- **CSE**: ₹9.2 LPA
- **IT**: ₹8.5 LPA
- **AIDS**: ₹10.1 LPA (Highest demand!)
- **ENTC**: ₹6.8 LPA
- **MECH**: ₹5.9 LPA
- **EE**: ₹6.5 LPA

**Training & Placement Cell**:
- Pre-placement training (aptitude, coding, HR)
- Mock interviews & group discussions
- Resume building workshops
- 100% placement assistance"""
        ]
    },
    {
        "tag": "hostel_facilities",
        "patterns": [
            "hostel", "accommodation", "hostel facilities", "hostel fees",
            "boys hostel", "girls hostel", "hostel rooms", "mess", "hostel life"
        ],
        "responses": [
            """**Hostel Facilities at TVIT**

🏢 **Infrastructure**:
- **Separate Hostels** for Boys & Girls
- **Capacity**: 600 students (300 each)
- **Location**: On-campus (2-min walk to academic blocks)
- **Building**: Modern 7-story structures

🛏️ **Room Options**:

1️⃣ **Standard Sharing** (3 students/room)
   - Beds with mattresses
   - Study tables & chairs
   - Cupboards
   - **Fees**: ₹60,000/year

2️⃣ **Premium Sharing** (2 students/room)
   - All standard amenities + AC
   - Attached bathroom
   - **Fees**: ₹85,000/year

🍽️ **Mess Facilities**:
- **Capacity**: 400 students
- **Meals**: Breakfast, Lunch, Snacks, Dinner
- **Menu**: North & South Indian, Weekly special
- **Hygiene**: ISO certified kitchen
- **Charges**: ₹35,000/year (₹95/day)

⚡ **Amenities**:
✅ 24/7 WiFi (100 Mbps)
✅ Hot & cold water
✅ Laundry service
✅ Common TV room
✅ Gym & indoor games
✅ Reading room
✅ 24/7 security & CCTV
✅ Biometric access control
✅ Medical room
✅ Warden on all floors

**Hostel Rules**:
- Curfew: 10:00 PM (extendable with permission)
- Visitors allowed: 10 AM - 6 PM
- No ragging (strict action)

**Allocation**: First-come-first-served during admission"""
        ]
    },
    {
        "tag": "library_facilities",
        "patterns": [
            "library", "books", "library facilities", "digital library",
            "library timing", "how many books", "library resources"
        ],
        "responses": [
            """**Central Library - TVIT**

📚 **Collection**:
- **Physical Books**: 52,000+
- **E-Books**: 1,20,000+ (Springer, Wiley, McGraw-Hill)
- **Journals**: 150+ National & International
- **Magazines**: 40+ subscriptions
- **Project Reports**: 8,000+ past student projects

💻 **Digital Resources**:
✅ **IEEE Digital Library** - Full access
✅ **ACM Digital Library** - Full access
✅ **NPTEL Video Lectures** - All subjects
✅ **Coursera/Udemy** - Institutional access
✅ **DELNET** membership

🏛️ **Infrastructure**:
- **Area**: 3,500 sq. ft (2 floors)
- **Seating**: 250 students
- **Reading Halls**: Separate for UG & PG
- **Discussion Rooms**: 4 soundproof rooms
- **Computer Section**: 50 systems with internet

📖 **Facilities**:
🔹 **Kindle Lending**: Borrow e-readers
🔹 **Reference Section**: Reference-only rare books
🔹 **Reprography**: Printing & scanning
🔹 **Book Bank**: For economically weaker students
🔹 **OPAC System**: Online catalog search

⏰ **Timings**:
- **Mon-Sat**: 8:00 AM - 8:00 PM
- **Sunday**: 9:00 AM - 5:00 PM
- **Exam Period**: Extended till 10 PM

**Services**:
- Book issue: 3 books for 15 days
- Renewal: Online through portal
- Inter-library loan available"""
        ]
    },
    {
        "tag": "campus_facilities",
        "patterns": [
            "campus", "infrastructure", "facilities", "campus life",
            "what facilities available", "campus infrastructure", "campus size"
        ],
        "responses": [
            """**Campus Facilities at TVIT**

🏫 **Campus Overview**:
- **Area**: 50 acres of green campus
- **Location**: IT Park Road, Hinjewadi (Pune's Silicon Valley)
- **Buildings**: 8 academic blocks + 2 hostel towers
- **Connectivity**: Metro Line 3, PMPML buses

🔬 **Laboratories**:
✅ **120+ Labs** across all departments
✅ Latest equipment (Industry 4.0 ready)
✅ Cloud Computing Lab (AWS, Azure)
✅ AI & Machine Learning Lab (GPU systems)
✅ IoT & Robotics Lab
✅ VLSI Design Lab
✅ CAD/CAM Workshop

🎓 **Smart Classrooms**:
- 80 AC classrooms
- Digital boards & projectors
- Audio recording for lectures
- Ergonomic seating

💡 **Innovation & Incubation Center**:
- **Startup Support**: Funding up to ₹5 lakhs
- **Mentorship**: Industry experts
- **Co-working Space**: 24/7 access
- **3D Printing & Prototyping** lab

🏋️ **Sports Complex**:
- Cricket ground (full-size)
- Football field
- Basketball & Volleyball courts
- Badminton courts (6 indoor)
- Table Tennis (12 tables)
- Chess room
- Fully equipped Gym
- Yoga & meditation center

🍔 **Food & Dining**:
- Main Canteen (500 capacity)
- 3 Food Courts
- Cafeteria (coffee & snacks)
- Night canteen (hostel students)

🏥 **Healthcare**:
- Medical center with trained nurses
- Doctor on-call 24/7
- Tie-up with nearby hospitals
- Medicine store

🚌 **Transport**:
- College buses (15 routes across Pune)
- Two-wheeler parking (1000+ capacity)
- Four-wheeler parking (200+)

🌐 **Connectivity**:
- Campus-wide WiFi (500 Mbps)
- 24/7 internet access
- Digital learning management system

🔒 **Security**:
- 24/7 security guards
- CCTV surveillance
- Biometric attendance
- Fire safety systems"""
        ]
    },
    {
        "tag": "faculty_information",
        "patterns": [
            "faculty", "teachers", "professors", "HOD", "staff",
            "faculty qualifications", "teaching staff", "experienced faculty"
        ],
        "responses": [
            """**Faculty at TVIT**

👨‍🏫 **Faculty Strength**:
- **Total Faculty**: 200+
- **Professors**: 25
- **Associate Professors**: 65
- **Assistant Professors**: 110
- **PhD Holders**: 85+
- **Industry Experience**: 60+ faculty with corporate background

📚 **Qualifications**:
✅ All faculty members: M.Tech/M.E or higher
✅ 40%+ with PhD degrees
✅ IIT/NIT alumni: 35+
✅ International experience: 20+

🏆 **Key Faculty**:

**Principal**: Dr. V.K. Patil
- PhD from IIT Bombay
- 25+ years in academia & industry

**CSE HOD**: Dr. Anita Desai
- PhD in AI & Machine Learning
- 40+ research publications
- Google India collaboration

**IT HOD**: Dr. Rajesh Sharma
- PhD from IIT Delhi
- Ex-TCS Senior Architect (12 years)
- Cybersecurity expert

**Department Achievements**:
- 250+ research papers published (last 3 years)
- 15 patents filed
- ₹2.5 Cr research funding
- Industry consultancy projects

**Teaching Methodology**:
✅ Project-based learning
✅ Flipped classroom
✅ Industry guest lectures (monthly)
✅ Hands-on lab sessions
✅ Online learning resources
✅ Personalized mentoring

**Student-Faculty Ratio**: 15:1"""
        ]
    },
    {
        "tag": "documents_required",
        "patterns": [
            "documents required", "documents needed", "what documents",
            "admission documents", "certificates needed", "documents for admission"
        ],
        "responses": [
            """**Documents Required for Admission**

📎 **Mandatory Documents**:

1️⃣ **Academic Certificates**:
   ✅ 10th Marksheet & Passing Certificate
   ✅ 12th Marksheet & Passing Certificate
   ✅ HSC Leaving Certificate
   ✅ Migration Certificate (if applicable)

2️⃣ **Entrance Exam**:
   ✅ MHT-CET/JEE Main Scorecard
   ✅ Admit Card

3️⃣ **Identity Proof**:
   ✅ Aadhar Card (mandatory)
   ✅ PAN Card (optional)

4️⃣ **Residence Proof**:
   ✅ Domicile Certificate (for Maharashtra students)
   ✅ Nationality Certificate (if not Indian)

5️⃣ **Category Certificates** (if applicable):
   ✅ Caste Certificate (SC/ST/OBC/VJ/NT)
   ✅ Caste Validity Certificate
   ✅ Non-Creamy Layer Certificate (for OBC)
   ✅ EWS Certificate (family income < ₹8 LPA)

6️⃣ **Other Documents**:
   ✅ Income Certificate (for scholarships)
   ✅ Gap Certificate (if gap year taken)
   ✅ Passport size photos (10 copies)
   ✅ Transfer Certificate (from last institution)

**For NRI/International Students**:
📄 Passport copy
📄 Visa documents
📄 Equivalence certificate
📄 Medium of instruction certificate

**Document Submission**:
- Upload scanned copies during online registration
- Submit original documents during physical verification
- Keep 2 sets of photocopies (self-attested)

**Note**: All certificates must be from recognized boards/universities."""
        ]
    },
    {
        "tag": "clubs_activities",
        "patterns": [
            "clubs", "student clubs", "activities", "extracurricular",
            "technical clubs", "cultural activities", "GDSC", "IEEE", "student chapters"
        ],
        "responses": [
            """**Student Clubs & Activities at TVIT**

🚀 **Technical Clubs**:

1️⃣ **GDSC (Google Developer Student Club)**
   - Learn: Cloud, Android, Web, ML
   - Events: Hackathons, workshops
   - 500+ active members

2️⃣ **Microsoft Learn Student Club**
   - Azure certifications
   - Tech talks & bootcamps

3️⃣ **IEEE Student Branch**
   - Research paper publications
   - International conferences
   - Technical competitions

4️⃣ **ACM Student Chapter**
   - Competitive programming
   - Code contests (monthly)

5️⃣ **Coding Club**
   - LeetCode/Codeforces practice
   - Interview preparation
   - Coding competitions

6️⃣ **Robotics & Automation Club**
   - Robot building competitions
   - AutoCAD/SolidWorks training

🎨 **Cultural & Arts**:

🎭 **Drama Club**: Street plays, theatre
🎵 **Music Club**: Band, classical, Bollywood
💃 **Dance Club**: Classical, Western, Hip-hop
🖌️ **Art Club**: Painting, sketching, digital art

⚽ **Sports Clubs**:
- Cricket, Football, Basketball teams
- Athletics & Marathon club
- Adventure club (trekking, camping)

📸 **Media & Creative**:
- Photography Club
- Film Making Club
- Content Writing Team

🤝 **Social Service**:
- NSS (National Service Scheme) - 200+ volunteers
- Rotaract Club
- Blood Donation Drives
- Village Adoption Program

🎪 **Annual Events**:
📅 **TechFest** (September) - 5000+ participants
📅 **Cultural Fest** (February) - Celebrity nights
📅 **Sports Meet** (December) - Inter-college
📅 **Hackathons** - Quarterly events

**Benefits of Joining**:
✅ Skill development
✅ Networking opportunities
✅ Certificates of participation
✅ Resume building
✅ Leadership roles"""
        ]
    },
    {
        "tag": "contact_information",
        "patterns": [
            "contact", "phone number", "email", "address", "contact details",
            "how to contact", "customer care", "helpline", "admission office contact"
        ],
        "responses": [
            """**Contact TVIT**

📞 **Phone Numbers**:
- **Admission Helpline**: +91-98765-43210
- **Main Office**: 020-2749-1234
- **Placement Cell**: 020-2749-1235
- **Hostel Office**: 020-2749-1236
- **International Office**: +91-98765-43211

📧 **Email IDs**:
- **General Queries**: info@tvit.edu.in
- **Admissions**: admissions@tvit.edu.in
- **Scholarships**: scholarships@tvit.edu.in
- **International**: international@tvit.edu.in
- **Placements**: placement@tvit.edu.in

📍 **Address**:
TechVision Institute of Technology (TVIT)
IT Park Road, Hinjewadi Phase 1,
Pune, Maharashtra - 411057
India

🌐 **Website**: www.tvit.edu.in

📱 **Social Media**:
- LinkedIn: /techvision-institute
- Instagram: @tvit_official
- Facebook: /TVITPune
- YouTube: TVIT Official
- Twitter: @TVIT_Pune

🕒 **Office Hours**:
- **Working Days**: Monday - Saturday
- **Timing**: 9:00 AM - 5:00 PM
- **Admission Season**: Extended till 7:00 PM

🚗 **How to Reach**:
- **Metro**: Hinjewadi Station (Line 3) - 1 km
- **Bus**: PMPML Route 333, 334, 335
- **Private**: Ample parking available

**Walk-in**: Visitors welcome during office hours
**Virtual Tour**: Available on website"""
        ]
    },
    {
        "tag": "why_choose_tvit",
        "patterns": [
            "why TVIT", "why choose", "why join", "advantages",
            "what makes TVIT special", "why should I take admission",
            "benefits of TVIT", "unique features"
        ],
        "responses": [
            """**Why Choose TVIT?**

🏆 **Top 10 Reasons**:

1️⃣ **Excellent Placements**
   - 95% placement record
   - Highest: ₹28.5 LPA
   - 180+ companies recruit

2️⃣ **Strategic Location**
   - Heart of Pune's IT hub
   - Close to 500+ IT companies
   - Easy internship opportunities

3️⃣ **Industry Connections**
   - MoUs with Google, Microsoft, Amazon
   - Guest lectures by industry leaders
   - Live projects from companies

4️⃣ **Modern Infrastructure**
   - 50-acre green campus
   - 120+ state-of-the-art labs
   - Smart classrooms with AC

5️⃣ **Research Focus**
   - ₹2.5 Cr research funding
   - 15 patents filed
   - Incubation center for startups

6️⃣ **NAAC A+ Accredited**
   - NBA accredited programs
   - Top 50 in Maharashtra
   - SPPU affiliated

7️⃣ **Expert Faculty**
   - 85+ PhD holders
   - IIT/NIT alumni
   - Industry experienced professors

8️⃣ **Global Exposure**
   - Student exchange programs (US, Europe)
   - International internships
   - Study abroad opportunities

9️⃣ **Holistic Development**
   - 25+ student clubs
   - Sports facilities
   - Personality development programs

🔟 **Scholarship Support**
   - Merit scholarships (50% waiver)
   - Need-based aid
   - Education loan assistance

**Student Testimonials**:
⭐⭐⭐⭐⭐ "Best decision of my life!" - Rohit S. (CSE 2024, placed at Amazon)

⭐⭐⭐⭐⭐ "Great campus, amazing faculty" - Priya M. (IT 2024, Microsoft)"""
        ]
    },
    {
        "tag": "internship_opportunities",
        "patterns": [
            "internship", "internships", "summer internship", "industrial training",
            "intern opportunities", "company internships"
        ],
        "responses": [
            """**Internship Opportunities at TVIT**

🎯 **Mandatory Internships**:
- **After 2nd Year**: 4-week summer internship
- **After 3rd Year**: 8-week industrial training
- **Final Year**: 6-month project (optional industry)

💼 **Internship Partners**:

**Tier 1 Companies**:
✅ Google (Summer of Code)
✅ Microsoft (Engage Program)
✅ Amazon (Machine Learning internship)
✅ Goldman Sachs (Engineering intern)

**Mass Internships**:
✅ TCS Digital (2-month paid)
✅ Infosys InStep (stipend: ₹20k/month)
✅ Cognizant GenC (stipend: ₹15k/month)

**Startups**:
✅ Flipkart, Swiggy, Zomato
✅ PhonePe, Razorpay
✅ Ola, Uber

**Stipend Range**:
- Top Companies: ₹50,000 - ₹1,00,000/month
- Medium Companies: ₹15,000 - ₹30,000/month
- Startups: ₹10,000 - ₹25,000/month
- Unpaid: Research internships

**Support Provided**:
📝 Resume building
📝 Interview preparation
📝 Company shortlisting help
📝 Pre-placement offers (PPO) guidance

**Internship Cell**:
- Coordinates with 200+ companies
- Sends bulk emails for opportunities
- Tracks student progress

**Success Rate**: 90% students get paid internships"""
        ]
    },
    {
        "tag": "international_collaborations",
        "patterns": [
            "international", "study abroad", "exchange program",
            "foreign university", "international exposure", "global programs"
        ],
        "responses": [
            """**International Programs at TVIT**

🌍 **Partner Universities**:

**USA**:
🇺🇸 University of California, Berkeley
🇺🇸 Arizona State University
🇺🇸 University of Texas, Austin

**Europe**:
🇩🇪 Technical University of Munich (Germany)
🇫🇷 Ecole Polytechnique (France)
🇳🇱 Delft University (Netherlands)

**Asia-Pacific**:
🇸🇬 National University of Singapore (NUS)
🇯🇵 Tokyo Institute of Technology
🇦🇺 University of Melbourne

📚 **Exchange Programs**:

1️⃣ **Semester Exchange** (One semester abroad)
   - Eligibility: 7.5+ CGPA, after 2nd year
   - Credits transfer: Yes
   - Cost: Partial scholarship available

2️⃣ **Summer School** (6-8 weeks)
   - Research projects
   - Cultural immersion
   - Certificate programs

3️⃣ **Dual Degree** (4+1 programs)
   - B.Tech from TVIT + M.S. from partner university
   - 5 years total

💰 **Financial Support**:
- Partial tuition waiver (30-50%)
- Travel grants (₹50,000)
- Accommodation assistance

**Recent Placements Abroad**:
🌎 15 students placed in USA (2024)
🌏 10 students in Europe
🌍 8 students in Singapore

**How to Apply**:
📧 Contact: international@tvit.edu.in
📅 Apply: 6 months before intended semester"""
        ]
    },
    {
        "tag": "exam_pattern",
        "patterns": [
            "exam", "examination", "exam pattern", "grading system",
            "how exams conducted", "internal assessment", "marks distribution"
        ],
        "responses": [
            """**Examination System at TVIT**

📊 **Grading System** (based on SPPU norms):

**Theory Subjects**:
- **Internal Assessment**: 30 marks
  - Test 1: 10 marks
  - Test 2: 10 marks  
  - Assignments/Attendance: 10 marks
- **End-Semester Exam**: 70 marks
- **Total**: 100 marks

**Practical/Lab Subjects**:
- **Term Work**: 25 marks
- **Practical Exam**: 25 marks
- **Total**: 50 marks

🎯 **Grade Scale**:
| Marks | Grade | Points |
|-------|-------|--------|
| 70-100 | O (Outstanding) | 10 |
| 60-69 | A+ (Excellent) | 9 |
| 55-59 | A (Very Good) | 8 |
| 50-54 | B+ (Good) | 7 |
| 45-49 | B (Above Average) | 6 |
| 40-44 | C (Average) | 5 |
| <40   | F (Fail) | 0 |

**CGPA Calculation**: Weighted average of all semesters

**Exam Schedule**:
📅 **Mid-Semester Tests**: Week 8-9 of semester
📅 **End-Semester**: As per SPPU calendar (May/Nov-Dec)

**Passing Criteria**:
✅ Minimum 40% in each subject (Internal + External)
✅ Minimum 40% in semester exams separately

**Re-Examination**:
- ATKT (Allowed To Keep Terms) system
- Can carry maximum 6 backlogs
- Improvement exams allowed

**Academic Calendar**:
- Odd Semester: July - December
- Even Semester: January - May"""
        ]
    },
    {
        "tag": "alumni_network",
        "patterns": [
            "alumni", "pass outs", "alumni network", "notable alumni",
            "alumni achievements", "alumni association"
        ],
        "responses": [
            """**TVIT Alumni Network**

👥 **Alumni Strength**: 15,000+ across 25 years

🌟 **Notable Alumni**:

**Tech Leaders**:
🚀 **Amit Patel** (CSE 2008)
   - Senior Director, Google Cloud
   - Led Google Pay India team

🚀 **Sneha Kulkarni** (IT 2010)
   - Engineering Manager, Microsoft
   - Azure DevOps leadership

🚀 **Rahul Joshi** (CSE 2012)
   - Founding Engineer, Razorpay
   - Built payment gateway from scratch

**Entrepreneurs**:
💼 **Priya Sharma** (ENTC 2009)
   - Founder, TechNova Solutions
   - ₹50 Cr revenue startup

💼 **Karan Mehta** (MECH 2011)
   - Co-founder, GreenTech Motors
   - Electric vehicle startup

**Higher Education**:
🎓 50+ alumni at IITs/IIMs
🎓 100+ with MS from US universities
🎓 20+ PhDs from top global universities

**Global Presence**:
🌎 USA: 1,200+ alumni
🌍 UK/Europe: 400+ alumni
🌏 Singapore/Australia: 300+ alumni
🇮🇳 India: 13,000+ alumni

**Alumni Association Activities**:
✅ Annual Alumni Meet (December)
✅ Guest lectures & mentorship
✅ Job referrals & networking
✅ Scholarship funding (₹10 lakhs/year)
✅ Industry collaborations

**Connect with Alumni**:
📧 alumni@tvit.edu.in
🌐 LinkedIn: TVIT Alumni Network (8000+ members)

**Alumni Perks**:
- Free library access
- Campus visit anytime
- Discounts on certification courses
- Lifetime email ID"""
        ]
    },
    {
        "tag": "research_opportunities",
        "patterns": [
            "research", "PhD", "research work", "publications",
            "research facilities", "M.Tech research", "research projects"
        ],
        "responses": [
            """**Research at TVIT**

🔬 **Research Centers**:

1️⃣ **Center for AI & Data Science**
   - Focus: Machine Learning, NLP, Computer Vision
   - Funding: ₹80 lakhs
   - Equipment: GPU cluster (NVIDIA A100)

2️⃣ **IoT & Embedded Systems Lab**
   - Focus: Smart cities, Industrial IoT
   - Industry partners: Siemens, Bosch

3️⃣ **VLSI Design Center**
   - Focus: Chip design, Low-power systems
   - Tools: Cadence, Synopsys

4️⃣ **Renewable Energy Lab**
   - Focus: Solar, Wind, Smart Grid
   - Funding: ₹60 lakhs

**Research Output** (Last 3 years):
📄 250+ papers in SCI/Scopus journals
📄 15 patents filed (5 granted)
📄 ₹2.5 Cr external funding
📄 50+ international conferences

**PhD Program**:
📚 **Specializations**: All engineering branches
📚 **Duration**: 3-5 years (full-time), 4-6 years (part-time)
📚 **Eligibility**: M.Tech/M.E. with 55% or GATE qualified
📚 **Seats**: 30 per year
📚 **Stipend**: ₹31,000/month (MHRD/UGC)

**M.Tech Research**:
- All students work on research projects
- Publication encouraged
- Conference funding provided

**Undergraduate Research**:
✅ Summer Research Internship Program (SRIP)
✅ Final year projects with research component
✅ Paper publication support

**Collaborations**:
🤝 IIT Bombay
🤝 DRDO Labs
🤝 ISRO
🤝 C-DAC Pune

**Student Benefits**:
- Co-authorship opportunities
- Conference travel funding
- Advanced equipment access
- Industry exposure"""
        ]
    },
    {
        "tag": "campus_life_culture",
        "patterns": [
            "campus life", "student life", "college culture", "day to day",
            "typical day", "college experience", "student activities"
        ],
        "responses": [
            """**Campus Life at TVIT**

📅 **A Typical Day**:

**Morning** (8:00 AM - 1:00 PM):
🔔 Classes begin at 9:00 AM
📚 4 lectures (55 min each) with breaks
☕ Canteen snacks between classes

**Afternoon** (1:00 PM - 5:00 PM):
🍽️ Lunch break (1-2 PM)
🔬 Lab sessions / Tutorials
💻 Project work / Library study

**Evening** (5:00 PM onwards):
⚽ Sports & gym time
🎭 Club activities & meetings
📖 Self-study / assignments

**Weekend**:
🎪 Workshops & seminars on Saturday
🎊 Fest preparations
🏞️ College trips & outings

🎉 **Annual Events**:

**September - TechVista** (Technical Fest)
- 3-day mega event
- 5000+ participants from 100+ colleges
- Coding, robotics, paper presentations
- Prize money: ₹5 lakhs
- Pro-shows by tech influencers

**February - Kalakriti** (Cultural Fest)
- 2-day celebration
- Dance, music, drama competitions
- Fashion show
- Celebrity nights (past: Amit Trivedi, Sunidhi Chauhan)
- Food stalls & flea market

**December - Sportz Arena** (Sports Meet)
- Inter-college tournaments
- Cricket, football, athletics
- E-sports championship

**Regular Activities:**
✨ Weekly club meetings
✨ Monthly hackathons
✨ Guest lectures (industry experts)
✨ Blood donation camps
✨ Social service drives

**Student Facilities**:
☕ Multiple canteens (South Indian, Chinese, Fast food)
🎮 Gaming zone (indoor games)
📸 Photo points across campus
🌳 Meditation garden
🎵 Music jamming room

**Dress Code**:
👔 Formal on working days (White shirt, Navy pants, Maroon tie)
👕 Casuals allowed on Saturdays

**Campus Vibe**:
- Friendly & inclusive culture
- Zero tolerance for ragging
- Open-door policy with faculty
- Student-driven initiatives

**Hostel Life**:
🌙 Late night study groups
🍿 Movie screenings
🎂 Birthday celebrations
🏆 Inter-hostel competitions"""
        ]
    }
]

# Add all intents
enhanced_kb["intents"] = intents_data

# Save to file
with open('knowledge_base_enhanced.json', 'w', encoding='utf-8') as f:
    json.dump(enhanced_kb, f, indent=2, ensure_ascii=False)

print("✅ Enhanced knowledge base created successfully!")
print(f"📊 Total intents: {len(intents_data)}")
print(f"📄 File: knowledge_base_enhanced.json")
