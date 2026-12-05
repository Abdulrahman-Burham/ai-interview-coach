"""Database seeding utilities for initial JobRoles and demo records."""

from sqlalchemy.orm import Session

from app.models.job_role import JobRole


DEFAULT_JOB_ROLES = [
    {
        "slug": "ai-ml-engineer",
        "title_en": "AI / Machine Learning Engineer",
        "title_ar": "مهندس ذكاء اصطناعي وتعلم آلي",
        "category": "Artificial Intelligence",
        "description_en": "Designs, trains, evaluates, and deploys machine learning and deep learning models in production.",
        "description_ar": "تصميم وتدريب وتقييم ونشر نماذج التعلم الآلي والتعلم العميق في بيئات الإنتاج.",
        "required_skills": [
            "Python", "PyTorch", "Scikit-learn", "Machine Learning", "Deep Learning",
            "NLP", "SQL", "Docker", "Git", "Statistics",
        ],
        "preferred_skills": [
            "Transformers", "FastAPI", "MLflow", "Kubernetes", "Sentence Transformers", "OpenCV",
        ],
        "competencies": [
            "Model Evaluation & Validation",
            "Feature Engineering",
            "Neural Network Architectures",
            "ML System Design & Deployment",
        ],
    },
    {
        "slug": "backend-developer",
        "title_en": "Backend Software Engineer",
        "title_ar": "مهندس برمجيات خلفية (Backend)",
        "category": "Software Engineering",
        "description_en": "Builds scalable REST/GraphQL APIs, relational databases, authentication, and distributed backend systems.",
        "description_ar": "بناء واجهات برمجة التطبيقات القابلة للتوسع وقواعد البيانات العلائقية وأنظمة المصادقة والخدمات الخلفية.",
        "required_skills": [
            "Python", "FastAPI", "SQL", "PostgreSQL", "REST API", "Docker", "Git",
            "Authentication", "Unit Testing",
        ],
        "preferred_skills": [
            "Redis", "Celery", "Alembic", "Kubernetes", "CI/CD", "Microservices",
        ],
        "competencies": [
            "API Design & Security",
            "Database Modeling & Indexing",
            "Concurrency & Performance",
            "Testing & Observability",
        ],
    },
    {
        "slug": "frontend-developer",
        "title_en": "Frontend React Engineer",
        "title_ar": "مطور واجهات أمامية (React)",
        "category": "Software Engineering",
        "description_en": "Crafts accessible, responsive, high-performance web interfaces using React, TypeScript, and modern CSS.",
        "description_ar": "تطوير واجهات ويب متجاوبة وسريعة وسهلة الاستخدام باستخدام React و TypeScript وتقنيات التصميم الحديثة.",
        "required_skills": [
            "React", "TypeScript", "JavaScript", "HTML", "CSS", "Tailwind CSS", "Git", "REST API",
        ],
        "preferred_skills": [
            "Vite", "Next.js", "Framer Motion", "Vitest", "Accessibility", "State Management",
        ],
        "competencies": [
            "Component Architecture",
            "State & Async Data Fetching",
            "Responsive UI & Accessibility",
            "Frontend Performance Optimization",
        ],
    },
    {
        "slug": "full-stack-developer",
        "title_en": "Full-Stack Developer",
        "title_ar": "مطور متكامل (Full-Stack)",
        "category": "Software Engineering",
        "description_en": "Owns end-to-end feature delivery across React/TypeScript frontends, Python/Node APIs, and relational databases.",
        "description_ar": "تطوير الميزات بشكل متكامل عبر الواجهات الأمامية والخلفية وقواعد البيانات.",
        "required_skills": [
            "React", "TypeScript", "Python", "FastAPI", "SQL", "PostgreSQL", "Docker", "Git",
        ],
        "preferred_skills": [
            "Tailwind CSS", "CI/CD", "Redis", "Testing", "Linux",
        ],
        "competencies": [
            "End-to-End System Design",
            "API Contracts & Validation",
            "Database Migrations",
            "Deployment & DevOps",
        ],
    },
    {
        "slug": "data-scientist",
        "title_en": "Data Scientist",
        "title_ar": "عالم بيانات",
        "category": "Data & Analytics",
        "description_en": "Extracts actionable insights through statistical modeling, experimentation, visualization, and predictive ML.",
        "description_ar": "استخلاص الرؤى من البيانات باستخدام التحليل الإحصائي والتجارب والنمذجة التنبؤية.",
        "required_skills": [
            "Python", "SQL", "Pandas", "NumPy", "Scikit-learn", "Statistics", "Data Visualization",
        ],
        "preferred_skills": [
            "PyTorch", "A/B Testing", "Feature Engineering", "Jupyter", "NLP",
        ],
        "competencies": [
            "Statistical Hypothesis Testing",
            "Exploratory Data Analysis",
            "Predictive Modeling",
            "Communicating Insights to Stakeholders",
        ],
    },
    {
        "slug": "computer-vision-engineer",
        "title_en": "Computer Vision Engineer",
        "title_ar": "مهندس رؤية حاسوبية",
        "category": "Artificial Intelligence",
        "description_en": "Develops real-time image and video processing pipelines for detection, tracking, pose estimation, and OCR.",
        "description_ar": "تطوير أنظمة معالجة الصور والفيديو لاكتشاف الكائنات وتتبع الحركة وتقدير الوضعيات.",
        "required_skills": [
            "Python", "OpenCV", "MediaPipe", "PyTorch", "Deep Learning", "NumPy", "Computer Vision",
        ],
        "preferred_skills": [
            "ONNX", "YOLO", "TensorRT", "C++", "Docker", "FastAPI",
        ],
        "competencies": [
            "Image Processing & Geometry",
            "Object Detection & Landmark Tracking",
            "Model Optimization for Edge/CPU",
            "Benchmarking & Error Analysis",
        ],
    },
    {
        "slug": "nlp-engineer",
        "title_en": "NLP & LLM Engineer",
        "title_ar": "مهندس معالجة لغات طبيعية ونماذج لغوية",
        "category": "Artificial Intelligence",
        "description_en": "Builds text extraction, semantic search, RAG pipelines, and structured LLM evaluation systems.",
        "description_ar": "بناء أنظمة استخراج النصوص والبحث الدلالي وتقييم النماذج اللغوية الكبيرة.",
        "required_skills": [
            "Python", "NLP", "Transformers", "Hugging Face", "PyTorch", "Sentence Transformers", "spaCy",
        ],
        "preferred_skills": [
            "LLM", "RAG", "FastAPI", "Vector Databases", "Prompt Engineering",
        ],
        "competencies": [
            "Tokenization & Embeddings",
            "Structured Extraction & Prompting",
            "RAG & Retrieval Evaluation",
            "Hallucination & Bias Mitigation",
        ],
    },
    {
        "slug": "devops-engineer",
        "title_en": "DevOps / MLOps Engineer",
        "title_ar": "مهندس DevOps / MLOps",
        "category": "Infrastructure",
        "description_en": "Automates CI/CD pipelines, container orchestration, infrastructure-as-code, and observability.",
        "description_ar": "أتمتة خطوط التكامل والنشر المستمر وإدارة الحاويات والبنية التحتية والمراقبة.",
        "required_skills": [
            "Docker", "Linux", "Git", "CI/CD", "GitHub Actions", "Python", "Bash",
        ],
        "preferred_skills": [
            "Kubernetes", "Terraform", "AWS", "Prometheus", "Nginx", "PostgreSQL",
        ],
        "competencies": [
            "Containerization & Orchestration",
            "CI/CD Automation",
            "Security & Secrets Management",
            "Monitoring & Incident Response",
        ],
    },
]


def seed_job_roles(db: Session) -> int:
    """Insert default job roles if they do not exist. Returns count added."""
    added = 0
    for role_data in DEFAULT_JOB_ROLES:
        existing = db.query(JobRole).filter(JobRole.slug == role_data["slug"]).first()
        if not existing:
            db.add(JobRole(**role_data))
            added += 1
    if added:
        db.commit()
    return added
