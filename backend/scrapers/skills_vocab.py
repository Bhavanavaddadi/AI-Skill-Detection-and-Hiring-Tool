"""
Keyword-based skill extractor. No LLM needed — fast, free, deterministic.
Used by all scrapers to extract skills from raw text.
"""
import re
from typing import List

SKILLS_VOCAB = [
    # Languages
    "Python", "JavaScript", "TypeScript", "Go", "Golang", "Rust", "Java", "C++", "C#",
    "Swift", "Kotlin", "R", "Scala", "PHP", "Ruby", "Dart", "MATLAB", "Julia", "Bash",
    "Shell", "SQL", "Solidity", "CUDA", "Perl", "Haskell", "Elixir", "Clojure", "F#",
    "Groovy", "Lua", "Assembly", "VHDL", "Verilog",
    # ML / AI
    "TensorFlow", "PyTorch", "Keras", "scikit-learn", "XGBoost", "LightGBM", "CatBoost",
    "Hugging Face", "Transformers", "BERT", "GPT", "GPT-4", "LLM", "LLMs",
    "LangChain", "LangGraph", "LlamaIndex", "RAG", "RLHF", "LoRA", "QLoRA",
    "MLflow", "Kubeflow", "MLOps", "OpenCV", "YOLO", "Computer Vision",
    "NLP", "Natural Language Processing", "Deep Learning", "Machine Learning",
    "Reinforcement Learning", "Fine-tuning", "Prompt Engineering",
    "Vector Database", "Embeddings", "Semantic Search", "Stable Diffusion",
    "Generative AI", "GenAI", "AI Agents", "AutoML", "Feature Engineering",
    "Recommender Systems", "Time Series", "Anomaly Detection",
    # Data Engineering
    "Pandas", "NumPy", "Spark", "Apache Spark", "Kafka", "Apache Kafka",
    "Airflow", "Apache Airflow", "dbt", "Snowflake", "BigQuery", "Redshift",
    "Databricks", "Hadoop", "Hive", "Flink", "Apache Flink", "Tableau", "Power BI",
    "Looker", "Metabase", "ETL", "ELT", "Data Warehouse", "Data Lake", "Delta Lake",
    "Feature Store", "A/B Testing", "Experiment Tracking", "Data Modeling",
    "Dagster", "Prefect", "dask", "Polars",
    # Databases
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch", "DynamoDB",
    "Cassandra", "Neo4j", "SQLite", "Oracle", "ClickHouse", "Pinecone",
    "ChromaDB", "Weaviate", "Qdrant", "Milvus", "CockroachDB", "Supabase",
    "TimescaleDB", "MariaDB", "Couchbase", "RethinkDB", "FaunaDB",
    # Cloud
    "AWS", "GCP", "Azure", "S3", "EC2", "Lambda", "ECS", "EKS", "GKE",
    "Cloud Run", "Terraform", "Pulumi", "CDK", "CloudFormation", "Serverless",
    "Microservices", "Event-driven Architecture", "Multi-cloud", "Hybrid Cloud",
    "AWS SageMaker", "Vertex AI", "Azure ML", "Cloud Functions", "Fargate",
    # DevOps / Platform
    "Docker", "Kubernetes", "K8s", "Jenkins", "GitHub Actions", "GitLab CI",
    "CircleCI", "ArgoCD", "Helm", "Prometheus", "Grafana", "Datadog",
    "New Relic", "CI/CD", "DevOps", "SRE", "Infrastructure as Code",
    "Ansible", "Chef", "Puppet", "Linux", "Nginx", "Istio", "Service Mesh",
    "Vault", "Consul", "Nomad", "Packer", "Vagrant", "OpenTelemetry",
    # Web / Backend
    "React", "Vue", "Angular", "Next.js", "Nuxt", "Svelte", "Node.js",
    "Express", "FastAPI", "Django", "Flask", "Spring Boot", "GraphQL",
    "REST API", "gRPC", "WebSocket", "HTML", "CSS", "Tailwind",
    "Webpack", "Vite", "Redux", "Zustand", "tRPC", "Prisma",
    "NestJS", "Fastify", "Gin", "Echo", "Fiber", "Rails", "Laravel",
    # Mobile
    "iOS", "Android", "SwiftUI", "Jetpack Compose", "UIKit", "Core Data",
    "React Native", "Flutter", "Expo", "Capacitor",
    # Security
    "Penetration Testing", "OWASP", "SIEM", "IAM", "OAuth", "JWT",
    "SSL", "TLS", "Zero Trust", "SOC", "Incident Response",
    "Network Security", "Cloud Security", "Cryptography", "RBAC",
    "DevSecOps", "Threat Modeling", "Vulnerability Assessment",
    # Blockchain / Web3
    "Solidity", "Ethereum", "Web3", "Smart Contracts", "DeFi", "NFTs",
    "Hardhat", "Foundry", "IPFS", "Chainlink",
    # Embedded / Systems
    "RTOS", "Firmware", "Microcontrollers", "Arduino", "FPGA", "PCB Design",
    "ROS", "Sensor Fusion", "SLAM",
    # Process / Soft
    "Agile", "Scrum", "Kanban", "OKRs", "Stakeholder Management",
    "Leadership", "System Design", "Distributed Systems", "Algorithms",
    "Data Structures", "API Design", "Code Review", "Technical Writing",
    "Product Management", "Project Management", "Communication",
]

# Build compiled regex patterns once at import time
_PATTERNS: list[tuple[str, re.Pattern]] = [
    (skill, re.compile(r'\b' + re.escape(skill) + r'\b', re.IGNORECASE))
    for skill in SKILLS_VOCAB
]


def extract_skills_from_text(text: str) -> List[str]:
    """Return list of matched skills from text. O(vocab) but instant in practice."""
    if not text:
        return []
    found = []
    for skill, pattern in _PATTERNS:
        if pattern.search(text):
            found.append(skill)
    return found
