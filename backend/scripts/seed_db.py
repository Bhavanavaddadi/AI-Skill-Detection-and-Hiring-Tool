"""
Seed ChromaDB with 40+ job roles and their required skills.
Runs automatically at Docker startup. Idempotent.
"""
import sys
import os
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from config import settings

_ef = DefaultEmbeddingFunction()

JOB_ROLES = [
    ("Data Scientist", "Python, R, Machine Learning, Statistics, SQL, TensorFlow, PyTorch, Data Visualization, Pandas, NumPy, Scikit-learn, Jupyter, Hypothesis Testing"),
    ("Machine Learning Engineer", "Python, TensorFlow, PyTorch, MLOps, Docker, Kubernetes, Feature Engineering, Model Deployment, REST APIs, AWS SageMaker, MLflow, CI/CD"),
    ("Backend Software Engineer", "Python, Java, Node.js, REST APIs, SQL, PostgreSQL, Redis, Docker, Microservices, System Design, Git, AWS, gRPC"),
    ("Frontend Engineer", "React, TypeScript, JavaScript, HTML, CSS, Tailwind, Redux, Vite, GraphQL, REST APIs, Jest, Webpack, Performance Optimization"),
    ("Full Stack Engineer", "React, Node.js, Python, SQL, PostgreSQL, Docker, REST APIs, TypeScript, AWS, CI/CD, Git, Redis"),
    ("DevOps Engineer", "Kubernetes, Docker, Terraform, CI/CD, Jenkins, GitHub Actions, AWS, GCP, Linux, Bash, Monitoring, Prometheus, Grafana"),
    ("Cloud Architect", "AWS, GCP, Azure, Kubernetes, Terraform, Microservices, Security, Networking, Cost Optimization, Multi-cloud, IaC"),
    ("AI/ML Research Scientist", "Deep Learning, PyTorch, Research, Mathematics, Linear Algebra, Transformers, NLP, Computer Vision, Paper Writing, Python"),
    ("Data Engineer", "Python, Apache Spark, Kafka, Airflow, SQL, Data Warehousing, ETL, Snowflake, dbt, BigQuery, AWS Glue"),
    ("Product Manager", "Product Strategy, Roadmapping, Agile, User Research, Data Analysis, Stakeholder Management, A/B Testing, Jira, SQL basics"),
    ("UX/UI Designer", "Figma, User Research, Prototyping, Design Systems, Accessibility, Information Architecture, CSS basics, User Testing"),
    ("Cybersecurity Engineer", "Penetration Testing, Network Security, SIEM, Incident Response, Python, Linux, Cloud Security, OWASP, Cryptography"),
    ("Site Reliability Engineer", "Kubernetes, Linux, Python, Go, Monitoring, Incident Management, SLOs, Terraform, Distributed Systems"),
    ("Mobile Developer (iOS)", "Swift, SwiftUI, Xcode, Core Data, REST APIs, UIKit, App Store Publishing, Git, Unit Testing"),
    ("Mobile Developer (Android)", "Kotlin, Java, Android SDK, Jetpack Compose, REST APIs, Room, Git, Google Play Publishing"),
    ("Data Analyst", "SQL, Excel, Python, Tableau, Power BI, Statistics, Data Cleaning, Reporting, Business Intelligence"),
    ("Business Intelligence Developer", "SQL, Power BI, Tableau, Data Modeling, ETL, DAX, Data Warehousing, Excel, Stakeholder Communication"),
    ("NLP Engineer", "Python, Transformers, BERT, GPT, LangChain, spaCy, NLTK, Hugging Face, Fine-tuning, Vector Databases"),
    ("Computer Vision Engineer", "Python, OpenCV, PyTorch, TensorFlow, Image Segmentation, Object Detection, YOLO, CNNs, CUDA"),
    ("Blockchain Developer", "Solidity, Ethereum, Web3.js, Smart Contracts, DeFi, NFTs, Rust, Hardhat, Security Auditing"),
    ("Embedded Systems Engineer", "C, C++, RTOS, Firmware, Microcontrollers, Arduino, FPGA, PCB Design, Communication Protocols"),
    ("QA Engineer", "Test Automation, Selenium, Pytest, JIRA, CI/CD, Performance Testing, API Testing, Postman, Test Planning"),
    ("Scrum Master", "Agile, Scrum, Kanban, Facilitation, Conflict Resolution, Jira, Team Coaching, Sprint Planning"),
    ("Technical Program Manager", "Project Management, Agile, Cross-functional Coordination, Risk Management, Roadmapping, Communication, OKRs"),
    ("Solutions Architect", "AWS, System Design, Microservices, APIs, Security, Cost Analysis, Customer Engagement, Cloud Migration"),
    ("Data Science Manager", "Team Leadership, Machine Learning, Python, SQL, Strategic Planning, Stakeholder Management, Hiring, OKRs"),
    ("AI Product Manager", "AI/ML Concepts, Product Strategy, Data Analysis, LLMs, User Research, Roadmapping, Go-to-Market"),
    ("MLOps Engineer", "MLflow, Kubeflow, Docker, Kubernetes, Python, CI/CD, Model Monitoring, Feature Stores, Airflow, AWS"),
    ("Prompt Engineer", "LLMs, Prompt Design, Python, RAG, LangChain, Gemini, GPT-4, Evaluation Frameworks, JSON, API Integration"),
    ("Generative AI Engineer", "LLMs, LangChain, LangGraph, RAG, Vector Databases, Gemini, OpenAI API, Python, Fine-tuning, Agents"),
    ("Database Administrator", "PostgreSQL, MySQL, Oracle, Query Optimization, Backup & Recovery, Replication, SQL, Performance Tuning"),
    ("Network Engineer", "Cisco, TCP/IP, BGP, Firewalls, VPNs, Network Monitoring, OSPF, Load Balancing, Wireshark"),
    ("Technical Writer", "Documentation, Markdown, API Docs, Confluence, Git, Clear Communication, UX Writing, Developer Experience"),
    ("Growth Engineer", "Python, SQL, A/B Testing, Analytics, Experimentation, Product Metrics, Marketing Tech, Segment, Amplitude"),
    ("Platform Engineer", "Kubernetes, Terraform, Golang, Developer Tooling, Internal APIs, CI/CD, Security, Monitoring"),
    ("Robotics Engineer", "ROS, Python, C++, Sensor Fusion, SLAM, Control Systems, Computer Vision, Kinematics"),
    ("Quantitative Analyst", "Python, R, Statistics, Financial Modeling, Derivatives, Risk Analysis, SQL, Excel, Backtesting"),
    ("Healthcare AI Engineer", "Python, FHIR, DICOM, Medical Imaging, Clinical NLP, ML, Privacy Compliance, TensorFlow"),
    ("Recommendation Systems Engineer", "Python, Collaborative Filtering, Matrix Factorization, Spark, Real-time ML, A/B Testing, Redis"),
    ("Search Engineer", "Elasticsearch, Lucene, Information Retrieval, Python, Ranking Algorithms, Query Understanding, Solr"),
    ("AI Ethics Researcher", "AI Fairness, Bias Detection, Python, Policy Analysis, Responsible AI, Research, Communication"),
    ("LLM Fine-tuning Engineer", "Python, PyTorch, Transformers, LoRA, RLHF, Hugging Face, CUDA, Evaluation, Datasets"),
]


def seed():
    print("Connecting to ChromaDB...")
    for attempt in range(10):
        try:
            client = chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)
            client.heartbeat()
            print("ChromaDB connected.")
            break
        except Exception:
            print(f"Waiting for ChromaDB... attempt {attempt + 1}/10")
            time.sleep(3)
    else:
        print("ChromaDB unreachable. Exiting seed.")
        sys.exit(1)

    collection = client.get_or_create_collection(
        name=settings.chroma_collection,
        embedding_function=_ef,
        metadata={"hnsw:space": "cosine"},
    )

    existing = collection.count()
    if existing >= len(JOB_ROLES):
        print(f"ChromaDB already seeded with {existing} roles. Skipping.")
        return

    print(f"Seeding {len(JOB_ROLES)} job roles into ChromaDB...")
    ids, documents, metadatas = [], [], []

    for idx, (role, skills) in enumerate(JOB_ROLES):
        doc = f"{role}: {skills}"
        ids.append(f"role_{idx}")
        documents.append(doc)
        metadatas.append({"role": role, "skills": skills})
        print(f"  [{idx+1}/{len(JOB_ROLES)}] Queued: {role}")

    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
    print(f"Seeding complete. {len(JOB_ROLES)} roles stored.")


if __name__ == "__main__":
    seed()
