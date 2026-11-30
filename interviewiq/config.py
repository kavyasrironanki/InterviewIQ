"""App branding, interview domains, specializations, and difficulty levels."""

from dataclasses import dataclass


APP_NAME = "InterviewIQ"
TAGLINE = "AI-Powered Role-Based Interview Simulator"
INTERVIEW_LENGTHS = (5, 10, 15)
QUESTIONS_PER_ROUND = INTERVIEW_LENGTHS[0]
GEMINI_MODELS: tuple[str, ...] = (
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
)


@dataclass(frozen=True)
class Category:
    """A selectable interview specialization within a career domain."""

    id: str
    name: str
    icon: str
    blurb: str
    topics: tuple[str, ...]
    domain_id: str = "computer_science"
    domain_name: str = "Computer Science"
    question_mode: str = "technical"
    evaluation_criteria: tuple[str, ...] = ()


@dataclass(frozen=True)
class Domain:
    """A dashboard grouping for related interview specializations."""

    id: str
    name: str
    icon: str
    blurb: str
    specializations: tuple[str, ...]


@dataclass(frozen=True)
class Difficulty:
    id: str
    label: str
    detail: str


_PROGRAMMING_CRITERIA = (
    "solution correctness and code quality",
    "algorithm selection and reasoning",
    "time and space complexity",
    "edge cases and testing approach",
)
_TECHNICAL_CRITERIA = (
    "technical accuracy and domain fundamentals",
    "practical application of relevant standards or methods",
    "diagnosis, safety, and risk awareness where relevant",
    "clear reasoning and communication",
)
_ANALYTICAL_CRITERIA = (
    "calculation or analytical accuracy",
    "appropriate assumptions, units, and methods",
    "interpretation of results and limitations",
    "clear reasoning and communication",
)
_PROFESSIONAL_CRITERIA = (
    "relevance to the role and situation",
    "structured, clear communication",
    "judgment, collaboration, and ethical awareness",
    "practical actions and measurable outcomes",
)


def _category(
    category_id: str,
    name: str,
    domain_id: str,
    domain_name: str,
    icon: str,
    blurb: str,
    topics: tuple[str, ...],
    question_mode: str,
    evaluation_criteria: tuple[str, ...],
) -> Category:
    return Category(
        id=category_id,
        name=name,
        icon=icon,
        blurb=blurb,
        topics=topics,
        domain_id=domain_id,
        domain_name=domain_name,
        question_mode=question_mode,
        evaluation_criteria=evaluation_criteria,
    )


SPECIALIZATIONS: tuple[Category, ...] = (
    _category(
        "python", "Python", "computer_science", "Computer Science", "🐍",
        "Python syntax, data structures, problem solving, and application design.",
        ("Python", "Data structures", "Functions", "OOP", "Standard library"),
        "programming", _PROGRAMMING_CRITERIA,
    ),
    _category(
        "java", "Java", "computer_science", "Computer Science", "☕",
        "Java language fundamentals, object-oriented design, and application development.",
        ("Java", "OOP", "Collections", "Exceptions", "JVM"),
        "programming", _PROGRAMMING_CRITERIA,
    ),
    _category(
        "cpp", "C++", "computer_science", "Computer Science", "⚙️",
        "C++ language features, memory, data structures, and efficient programming.",
        ("C++", "Memory", "OOP", "STL", "Performance"),
        "programming", _PROGRAMMING_CRITERIA,
    ),
    _category(
        "dsa", "Data Structures & Algorithms", "computer_science", "Computer Science", "🧩",
        "Algorithmic problem solving, data structures, correctness, and complexity.",
        ("Arrays", "Trees", "Graphs", "Sorting", "Complexity"),
        "programming", _PROGRAMMING_CRITERIA,
    ),
    _category(
        "dbms", "DBMS", "computer_science", "Computer Science", "🗄️",
        "Database design, SQL concepts, transactions, and reliable data systems.",
        ("SQL", "Normalization", "Transactions", "Indexes", "Data modeling"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "operating_systems", "Operating Systems", "computer_science", "Computer Science", "🖥️",
        "Processes, memory, concurrency, file systems, and operating-system concepts.",
        ("Processes", "Threads", "Memory", "Scheduling", "File systems"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "web_development", "Web Development", "computer_science", "Computer Science", "🌐",
        "Frontend and backend development, APIs, browser behavior, and web architecture.",
        ("HTML/CSS", "JavaScript", "APIs", "Accessibility", "Web security"),
        "programming", _PROGRAMMING_CRITERIA,
    ),
    _category(
        "ai_ml", "AI / ML", "ai_data", "AI and Data", "🤖",
        "Machine learning foundations, model evaluation, and practical deployment.",
        ("Supervised learning", "Metrics", "Overfitting", "Model choice", "Monitoring"),
        "programming", _PROGRAMMING_CRITERIA,
    ),
    _category(
        "data_science", "Data Science", "ai_data", "AI and Data", "📊",
        "Data preparation, statistical reasoning, modeling, and communicating insights.",
        ("Statistics", "Data cleaning", "Experimentation", "Modeling", "Visualization"),
        "programming", _ANALYTICAL_CRITERIA,
    ),
    _category(
        "data_analytics", "Data Analytics", "ai_data", "AI and Data", "📈",
        "Metrics, data interpretation, dashboards, and evidence-based decisions.",
        ("SQL concepts", "KPIs", "Data quality", "Dashboards", "Business insights"),
        "analytical", _ANALYTICAL_CRITERIA,
    ),
    _category(
        "deep_learning", "Deep Learning", "ai_data", "AI and Data", "🧠",
        "Neural networks, training behavior, model evaluation, and deployment trade-offs.",
        ("Neural networks", "Backpropagation", "Optimization", "Regularization", "Evaluation"),
        "programming", _PROGRAMMING_CRITERIA,
    ),
    _category(
        "cybersecurity", "Cybersecurity", "it_infrastructure", "IT and Infrastructure", "🔐",
        "Security principles, threat analysis, incident response, and risk reduction.",
        ("Threat modeling", "Identity", "Network security", "Incident response", "Risk"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "networking", "Networking", "it_infrastructure", "IT and Infrastructure", "🔌",
        "Network protocols, troubleshooting, architecture, and reliable connectivity.",
        ("TCP/IP", "DNS", "Routing", "Troubleshooting", "Network design"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "cloud_computing", "Cloud Computing", "it_infrastructure", "IT and Infrastructure", "☁️",
        "Cloud architecture, scalability, reliability, and cost-aware service design.",
        ("Cloud services", "Scalability", "Reliability", "Security", "Cost"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "devops", "DevOps", "it_infrastructure", "IT and Infrastructure", "🚀",
        "Delivery pipelines, automation, observability, and resilient operations.",
        ("CI/CD", "Containers", "Infrastructure as code", "Monitoring", "Incident response"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "ece", "Electronics & Communication (ECE)", "electronics", "Electronics", "📡",
        "Electronic circuits, communication systems, signals, and engineering practice.",
        ("Circuit analysis", "Signals", "Communication systems", "Components", "Testing"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "eee", "Electrical Engineering (EEE)", "electronics", "Electronics", "⚡",
        "Electrical machines, power systems, circuits, and safe engineering practice.",
        ("Power systems", "Electrical machines", "Circuit analysis", "Protection", "Safety"),
        "analytical", _ANALYTICAL_CRITERIA,
    ),
    _category(
        "vlsi", "VLSI", "electronics", "Electronics", "🔬",
        "Digital design, semiconductor fundamentals, verification, and implementation.",
        ("Digital logic", "CMOS", "Timing", "Verification", "Physical design"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "embedded_systems", "Embedded Systems", "electronics", "Electronics", "🛠️",
        "Microcontrollers, firmware, real-time constraints, and hardware integration.",
        ("Microcontrollers", "C fundamentals", "Interrupts", "Timing", "Debugging"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "iot", "Internet of Things (IoT)", "electronics", "Electronics", "📶",
        "Connected devices, sensors, communication, and secure IoT system design.",
        ("Sensors", "Connectivity", "Edge computing", "Device security", "Reliability"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "cad", "CAD", "mechanical_engineering", "Mechanical Engineering", "📐",
        "Engineering drawings, CAD workflows, design constraints, and validation.",
        ("Technical drawings", "3D modeling", "Tolerances", "Assemblies", "Design review"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "manufacturing", "Manufacturing", "mechanical_engineering", "Mechanical Engineering", "🏭",
        "Production processes, quality, process improvement, and safe operations.",
        ("Process planning", "Quality", "Lean methods", "Materials", "Safety"),
        "analytical", _ANALYTICAL_CRITERIA,
    ),
    _category(
        "thermodynamics", "Thermodynamics", "mechanical_engineering", "Mechanical Engineering", "🌡️",
        "Thermodynamic principles, energy balances, systems, and engineering calculations.",
        ("First law", "Cycles", "Heat transfer", "Energy balances", "Efficiency"),
        "analytical", _ANALYTICAL_CRITERIA,
    ),
    _category(
        "robotics", "Robotics", "mechanical_engineering", "Mechanical Engineering", "🦾",
        "Robot kinematics, sensing, control, integration, and operational safety.",
        ("Kinematics", "Sensors", "Control", "Actuators", "Safety"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "structural_engineering", "Structural Engineering", "civil_engineering", "Civil Engineering", "🏗️",
        "Structural behavior, load paths, design checks, and safety requirements.",
        ("Loads", "Materials", "Structural systems", "Codes", "Inspection"),
        "analytical", _ANALYTICAL_CRITERIA,
    ),
    _category(
        "construction", "Construction", "civil_engineering", "Civil Engineering", "🚧",
        "Construction planning, site coordination, quality, contracts, and safety.",
        ("Scheduling", "Site safety", "Quality control", "Materials", "Coordination"),
        "technical", _TECHNICAL_CRITERIA,
    ),
    _category(
        "surveying", "Surveying", "civil_engineering", "Civil Engineering", "🧭",
        "Survey methods, measurement, instruments, field data, and accuracy checks.",
        ("Leveling", "Total stations", "Coordinates", "Error analysis", "Field safety"),
        "analytical", _ANALYTICAL_CRITERIA,
    ),
    _category(
        "business_management", "Business & Management", "business_management", "Business and Management", "📋",
        "Planning, decision-making, team leadership, and business problem solving.",
        ("Strategy", "Operations", "Leadership", "Stakeholders", "Decision-making"),
        "professional", _PROFESSIONAL_CRITERIA,
    ),
    _category(
        "finance_accounting", "Finance & Accounting", "finance_accounting", "Finance and Accounting", "💹",
        "Financial statements, analysis, controls, budgeting, and numerical reasoning.",
        ("Financial statements", "Budgeting", "Ratios", "Reconciliation", "Controls"),
        "finance", _ANALYTICAL_CRITERIA,
    ),
    _category(
        "marketing_sales", "Marketing & Sales", "marketing_sales", "Marketing and Sales", "🎯",
        "Customer insight, campaign strategy, sales conversations, and performance metrics.",
        ("Customer needs", "Campaigns", "Sales pipeline", "Conversion", "Communication"),
        "professional", _PROFESSIONAL_CRITERIA,
    ),
    _category(
        "hr", "HR & Recruitment", "hr_recruitment", "HR and Recruitment", "🤝",
        "Behavioral, situational, recruiting, communication, and people operations.",
        ("Recruitment", "Teamwork", "Conflict", "Feedback", "STAR stories"),
        "professional", _PROFESSIONAL_CRITERIA,
    ),
    _category(
        "custom_role", "Custom Role", "custom_role", "Custom Role", "✨",
        "Create a practice round for your own branch, specialization, or job title.",
        ("Role-specific concepts", "Practical judgment", "Problem solving"),
        "custom", _PROFESSIONAL_CRITERIA,
    ),
)

# Kept as a compatibility alias for integrations that imported CATEGORIES.
CATEGORIES: tuple[Category, ...] = SPECIALIZATIONS

DOMAINS: tuple[Domain, ...] = (
    Domain("computer_science", "Computer Science", "💻", "Programming, algorithms, databases, systems, and web development.", ("python", "java", "cpp", "dsa", "dbms", "operating_systems", "web_development")),
    Domain("ai_data", "AI and Data", "🧠", "Machine learning, data science, analytics, and deep learning.", ("ai_ml", "data_science", "data_analytics", "deep_learning")),
    Domain("it_infrastructure", "IT and Infrastructure", "☁️", "Security, networks, cloud platforms, and reliable delivery.", ("cybersecurity", "networking", "cloud_computing", "devops")),
    Domain("electronics", "Electronics", "⚡", "Electronics, electrical engineering, chip design, embedded systems, and IoT.", ("ece", "eee", "vlsi", "embedded_systems", "iot")),
    Domain("mechanical_engineering", "Mechanical Engineering", "⚙️", "Design, manufacturing, thermal systems, and robotics.", ("cad", "manufacturing", "thermodynamics", "robotics")),
    Domain("civil_engineering", "Civil Engineering", "🏗️", "Structures, construction delivery, and surveying.", ("structural_engineering", "construction", "surveying")),
    Domain("business_management", "Business and Management", "📋", "Leadership, planning, operations, and business judgment.", ("business_management",)),
    Domain("finance_accounting", "Finance and Accounting", "💹", "Financial analysis, accounting practices, and controls.", ("finance_accounting",)),
    Domain("marketing_sales", "Marketing and Sales", "🎯", "Customer insight, marketing strategy, and commercial communication.", ("marketing_sales",)),
    Domain("hr_recruitment", "HR and Recruitment", "🤝", "People operations, recruiting, and behavioral interviews.", ("hr",)),
    Domain("custom_role", "Custom Role", "✨", "Enter any branch, specialization, or professional role.", ("custom_role",)),
)

DIFFICULTIES: tuple[Difficulty, ...] = (
    Difficulty("beginner", "Beginner", "Core ideas and straightforward questions"),
    Difficulty("intermediate", "Intermediate", "Applied questions that expect a short example"),
    Difficulty("advanced", "Advanced", "Tradeoffs, design reasoning, and deeper follow-ups"),
)

_CATEGORY_BY_ID = {category.id: category for category in SPECIALIZATIONS}
_DOMAIN_BY_ID = {domain.id: domain for domain in DOMAINS}
_CUSTOM_ROLE_MODE_HINTS = {
    "programming": ("developer", "programmer", "software", "web dev", "full stack", "frontend", "backend", "python", "java", "c++", "coding"),
    "finance": ("finance", "accountant", "accounting", "auditor", "bookkeeper"),
    "technical": ("engineer", "analyst", "scientist", "technician", "architect", "administrator", "security", "network", "cloud", "devops"),
}
_MODE_CRITERIA = {
    "programming": _PROGRAMMING_CRITERIA,
    "technical": _TECHNICAL_CRITERIA,
    "analytical": _ANALYTICAL_CRITERIA,
    "finance": _ANALYTICAL_CRITERIA,
    "professional": _PROFESSIONAL_CRITERIA,
}


def get_category(category_id: str) -> Category:
    try:
        return _CATEGORY_BY_ID[category_id]
    except KeyError as exc:
        raise KeyError(category_id) from exc


def get_domain(domain_id: str) -> Domain:
    try:
        return _DOMAIN_BY_ID[domain_id]
    except KeyError as exc:
        raise KeyError(domain_id) from exc


def get_categories_for_domain(domain_id: str) -> tuple[Category, ...]:
    domain = get_domain(domain_id)
    return tuple(_CATEGORY_BY_ID[item] for item in domain.specializations)


def get_difficulty(difficulty_id: str) -> Difficulty:
    for difficulty in DIFFICULTIES:
        if difficulty.id == difficulty_id:
            return difficulty
    raise KeyError(difficulty_id)


def get_role_mode(
    category_id: str, role_name: str = "", role_style: str = "auto"
) -> str:
    """Choose programming, technical, analytical, finance, or professional mode."""
    category = get_category(category_id)
    if category.question_mode != "custom":
        return category.question_mode
    if role_style in _MODE_CRITERIA:
        return role_style
    normalized = (role_name or "").casefold()
    for mode, hints in _CUSTOM_ROLE_MODE_HINTS.items():
        if any(hint in normalized for hint in hints):
            return mode
    return "professional"


def get_evaluation_criteria(
    category_id: str, role_name: str = "", role_style: str = "auto"
) -> tuple[str, ...]:
    category = get_category(category_id)
    if category.question_mode == "custom":
        return _MODE_CRITERIA[get_role_mode(category_id, role_name, role_style)]
    return category.evaluation_criteria
