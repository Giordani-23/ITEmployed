DAFTAR_SKILL = [
    "Python", "Java", "JavaScript", "PHP", "Golang", "Go", "C++", "C#", "Kotlin", "Swift",
    "React", "Vue", "Angular", "Laravel", "Django", "Flask", "Node.js", "Express",
    "SQL", "MySQL", "PostgreSQL", "MongoDB", "Redis",
    "Docker", "Kubernetes", "Git", "AWS", "Azure", "GCP", "CI/CD",
    "Flutter", "React Native", "Android", "iOS",
    "Excel", "Power BI", "Tableau", "Machine Learning",
]

SUB_BIDANG_LIST = [
    "Backend / SE",
    "Frontend",
    "Data / ML",
    "Mobile App",
    "Cloud / DevOps",
    "QA / Testing",
    "Lainnya",
]

SUB_BIDANG_KEYWORDS = {
    "Backend / SE": [
        "backend", "server", "api", "database", "fullstack", "full stack",
        "programmer", "software engineer", "system", "infrastruktur",
    ],
    "Frontend": [
        "frontend", "front-end", "ui", "ux", "web developer",
        "web developer", "web app",
    ],
    "Data / ML": [
        "data", "machine learning", "ml", "ai", "artificial intelligence",
        "data science", "data analyst", "data engineer", "big data",
    ],
    "Mobile App": [
        "mobile", "android", "ios", "flutter", "react native",
        "mobile developer", "app developer",
    ],
    "Cloud / DevOps": [
        "devops", "cloud", "infrastructure", "docker", "kubernetes",
        "ci/cd", "sre", "platform engineer",
    ],
    "QA / Testing": [
        "qa", "testing", "quality assurance", "test engineer",
        "quality", "automation test",
    ],
}

SKILL_TO_SUB_BIDANG = {
    "Python": ["Backend / SE", "Data / ML"],
    "Java": ["Backend / SE"],
    "JavaScript": ["Frontend", "Backend / SE"],
    "PHP": ["Backend / SE"],
    "Golang": ["Backend / SE"],
    "Go": ["Backend / SE"],
    "React": ["Frontend"],
    "Vue": ["Frontend"],
    "Angular": ["Frontend"],
    "Laravel": ["Backend / SE"],
    "Django": ["Backend / SE", "Data / ML"],
    "Flask": ["Backend / SE", "Data / ML"],
    "Node.js": ["Backend / SE", "Frontend"],
    "SQL": ["Backend / SE", "Data / ML"],
    "MySQL": ["Backend / SE"],
    "PostgreSQL": ["Backend / SE"],
    "MongoDB": ["Backend / SE"],
    "Docker": ["Cloud / DevOps"],
    "Kubernetes": ["Cloud / DevOps"],
    "AWS": ["Cloud / DevOps"],
    "Azure": ["Cloud / DevOps"],
    "GCP": ["Cloud / DevOps"],
    "Flutter": ["Mobile App"],
    "React Native": ["Mobile App"],
    "Android": ["Mobile App"],
    "iOS": ["Mobile App"],
    "Machine Learning": ["Data / ML"],
    "Power BI": ["Data / ML"],
    "Tableau": ["Data / ML"],
}


def klasifikasi_sub_bidang(nama_posisi, skills_str=""):
    pos_lower = nama_posisi.lower()

    for sub_bidang, keywords in SUB_BIDANG_KEYWORDS.items():
        if any(kw in pos_lower for kw in keywords):
            return sub_bidang

    if skills_str:
        skill_set = set(s.strip().lower() for s in skills_str.split(",") if s.strip())
        sub_bidang_count = {}
        for skill in skills_str.split(","):
            skill = skill.strip()
            if skill in SKILL_TO_SUB_BIDANG:
                for sb in SKILL_TO_SUB_BIDANG[skill]:
                    sub_bidang_count[sb] = sub_bidang_count.get(sb, 0) + 1
        if sub_bidang_count:
            return max(sub_bidang_count, key=sub_bidang_count.get)

    return "Lainnya"
