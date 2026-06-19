import json
import re
import time
from typing import AsyncIterator

from google import genai
from google.genai import types
from google.genai.errors import ServerError, ClientError

from config import settings
from services.entity_extractor import extract_entities
from services.skill_matcher import find_similar_roles

_client = genai.Client(api_key=settings.gemini_api_key)

_MODEL_FALLBACKS = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]


def _generate_with_fallback(prompt: str, config: types.GenerateContentConfig) -> any:
    last_exc = None
    for i, model in enumerate(_MODEL_FALLBACKS):
        try:
            return _client.models.generate_content(model=model, contents=prompt, config=config)
        except (ServerError, ClientError) as e:
            if e.code in (429, 503):
                wait = 5 if i < len(_MODEL_FALLBACKS) - 1 else 0
                print(f"[gemini] {model} returned {e.code}, trying next model in {wait}s...")
                last_exc = e
                if wait:
                    time.sleep(wait)
                continue
            raise
    raise last_exc or RuntimeError("All Gemini models unavailable")

_ANALYSIS_PROMPT = """You are an expert career advisor AI. Analyze the candidate's resume and the live market data below.

Candidate Entities:
{entities}

Semantically Similar Roles (from vector database):
{similar_roles}

Live Market Intelligence (scraped from real job boards, GitHub trending, HN, Reddit, Dev.to):
{market_context}

Return a JSON object with this exact structure:
{{
  "readiness_score": <integer 0-100>,
  "summary": "<2-3 sentence career summary>",
  "strengths": ["<strength1>", "<strength2>", "<strength3>"],
  "missing_skills": ["<skill1>", "<skill2>", "<skill3>", "<skill4>", "<skill5>"],
  "career_path": [
    {{"year": 1, "role": "<role>", "milestone": "<what to achieve>"}},
    {{"year": 2, "role": "<role>", "milestone": "<what to achieve>"}},
    {{"year": 3, "role": "<role>", "milestone": "<what to achieve>"}},
    {{"year": 5, "role": "<role>", "milestone": "<what to achieve>"}}
  ],
  "alternative_roles": [
    {{"role": "<role>", "match_reason": "<why this fits>"}},
    {{"role": "<role>", "match_reason": "<why this fits>"}},
    {{"role": "<role>", "match_reason": "<why this fits>"}}
  ],
  "immediate_actions": ["<action1>", "<action2>", "<action3>"],
  "market_insights": "<2-3 sentences specifically referencing what the live market data reveals about this candidate's positioning — mention trending skills, co-occurrence patterns, or gaps vs real job postings. Leave empty string if no market data available.>"
}}

When market data is available, use it to make missing_skills and immediate_actions grounded in what companies are actually hiring for right now."""

_STREAM_PROMPT = """You are an expert career advisor. Given this candidate's profile and live market intelligence, provide a detailed career analysis.

Candidate Profile:
Skills: {skills}
Experience: {years} years
Current/Past Roles: {roles}
Education: {education}

Top Matching Roles from our database:
{similar_roles}

Live Market Intelligence:
{market_context}

Provide a comprehensive career analysis covering:
1. Overall career readiness assessment (reference live market data where possible)
2. Key strengths to leverage
3. Critical skill gaps — prioritize gaps that real job postings are demanding right now
4. Recommended career trajectory (next 1, 2, 3, 5 years)
5. Alternative career paths worth considering
6. Immediate action items for the next 90 days (grounded in market trends)

Be specific, actionable, and encouraging."""


def _get_market_context(skills: list[str], similar_roles: list[dict]) -> dict:
    """
    Pull live market intelligence from knowledge graph.
    Returns {} silently if graph hasn't been built yet (scrape not run).
    """
    try:
        from services.knowledge_graph import KnowledgeGraph
        kg = KnowledgeGraph.load()
        if kg.G.number_of_nodes() == 0:
            return {}

        candidate_set = {s.lower() for s in skills}
        top_role = similar_roles[0]["role"] if similar_roles else None

        # Gap analysis vs best matching role
        gap = kg.gap_analysis(skills, role_name=top_role)

        # Trending community skills the candidate doesn't have
        stats = kg.stats()
        trending_missing = [
            t for t in stats.get("trending_in_community", [])
            if t["skill"].lower() not in candidate_set
        ][:5]

        # Skills that strongly co-occur with the candidate's existing skills
        # (what you should learn next, given what you already know)
        cooccur_suggestions: list[dict] = []
        seen: set[str] = set()
        for skill in skills[:6]:
            result = kg.skill_neighbors(skill)
            if "error" in result:
                continue
            for conn in result.get("connections", []):
                if (
                    conn["type"] == "skill"
                    and conn["edge_type"] == "co_occurs"
                    and conn["name"].lower() not in candidate_set
                    and conn["name"] not in seen
                ):
                    cooccur_suggestions.append({
                        "skill": conn["name"],
                        "pairs_with": skill,
                        "co_occurrence_count": conn["weight"],
                    })
                    seen.add(conn["name"])

        cooccur_suggestions.sort(key=lambda x: x["co_occurrence_count"], reverse=True)

        return {
            "gap_analysis_vs_top_role": gap,
            "trending_in_community_you_lack": trending_missing,
            "skills_that_pair_with_yours": cooccur_suggestions[:8],
            "data_source": "live scraped — job boards, GitHub, HN, Reddit, Dev.to",
        }
    except Exception as e:
        print(f"[market_context] Graph unavailable: {e}")
        return {}


def _format_market_context_for_prompt(ctx: dict) -> str:
    if not ctx:
        return "No live market data yet. Run POST /api/scraper/run to populate."

    lines = []

    gap = ctx.get("gap_analysis_vs_top_role", {})
    if gap:
        role = gap.get("role", "")
        match_pct = gap.get("match_pct", 0)
        missing = [m["skill"] for m in gap.get("missing_skills", [])[:8]]
        lines.append(f"Gap vs '{role}' role ({match_pct}% match): missing {missing}")

    trending = ctx.get("trending_in_community_you_lack", [])
    if trending:
        names = [t["skill"] for t in trending]
        lines.append(f"Trending in developer community (GitHub/HN/Reddit) but missing from profile: {names}")

    cooccur = ctx.get("skills_that_pair_with_yours", [])
    if cooccur:
        pairs = [f"{c['skill']} (pairs with {c['pairs_with']})" for c in cooccur[:5]]
        lines.append(f"Skills that co-occur with yours in real job postings: {pairs}")

    return "\n".join(lines) if lines else "Market data loaded but sparse."


def analyze_career(resume_text: str, target_role: str = "") -> dict:
    entities = extract_entities(resume_text)
    skills = entities.get("skills", [])

    skills_query = [target_role] + skills[:5] if target_role else skills
    similar_roles = find_similar_roles(skills_query, top_k=5)

    market_context = _get_market_context(skills, similar_roles)
    market_context_str = _format_market_context_for_prompt(market_context)

    prompt = _ANALYSIS_PROMPT.format(
        entities=json.dumps(entities, indent=2),
        similar_roles=json.dumps(similar_roles, indent=2),
        market_context=market_context_str,
    )

    response = _generate_with_fallback(
        prompt,
        types.GenerateContentConfig(response_mime_type="application/json", temperature=0.3),
    )

    try:
        result = json.loads(response.text)
    except json.JSONDecodeError:
        match = re.search(r'\{.*\}', response.text, re.DOTALL)
        result = json.loads(match.group()) if match else {}

    result["entities"] = entities
    result["similar_roles"] = similar_roles
    result["market_context"] = market_context  # raw graph data for frontend
    return result


_PROJECT_PROMPT = """You are a senior technical recruiter at a top tech company (Google, Meta, Amazon, Stripe, etc.) who reviews thousands of resumes every year.

Analyze the PROJECTS section of this candidate's resume. You will do three things:
1. Benchmark each existing project against top-company standards
2. Identify what PROJECT TYPES/CATEGORIES top-company applicants for this role typically have that this candidate is completely missing
3. Recommend specific new projects the candidate should BUILD to close that gap

Resume text:
{resume_text}

Target role: {target_role}

Top-company project hallmarks you evaluate each existing project against:
- Quantified impact: exact metrics ("reduced API latency from 800ms to 120ms", "served 2M daily active users", "saved $40K/year")
- Real scale: mentions actual users, requests/sec, data volume, or team size
- Technical depth: specific architectural decisions with rationale, not just "built with React"
- Business impact: connects technical choices to business outcomes
- Complexity signals: distributed systems, ML pipelines, real-time processing, security, performance optimization
- Production deployment: real users or open-source adoption, not just personal/tutorial projects
- Problem framing: clearly states the problem being solved before the solution

Return a JSON object with this EXACT structure:
{{
  "projects": [
    {{
      "name": "<project name extracted from resume>",
      "current_description": "<what the resume currently says — quote it closely>",
      "tech_stack": ["<tech1>", "<tech2>"],
      "benchmark_score": <integer 0-100>,
      "score_label": "<one of: Exceptional | Strong | Average | Needs Work | Weak>",
      "what_works": "<what is already good about this project entry>",
      "critical_gaps": ["<specific gap1>", "<specific gap2>", "<specific gap3>"],
      "top_company_version": "<a fully rewritten version of this project description as it would appear on a top-company engineer's resume — add real-sounding metrics, scale, impact, and depth that the candidate COULD realistically add if true>",
      "specific_actions": ["<concrete action to improve project or its description>", "<action2>", "<action3>"]
    }}
  ],
  "overall_project_score": <integer 0-100>,
  "overall_verdict": "<2-3 sentences on how this candidate's projects compare to top-company applicants overall>",
  "top_missing_pattern": "<the single biggest pattern missing across ALL projects — e.g. No metrics in any project / All projects are tutorial-style / No production deployments>",
  "priority_upgrade": "<which existing project to improve FIRST and a one-line reason why — highest ROI>",
  "project_type_gaps": [
    {{
      "category": "<category of project type — e.g. Distributed Systems / ML Pipeline / Open Source Contribution / System Design Demo / Real-Time App>",
      "why_it_matters": "<why top-company applicants for this role always have this type — what signal it sends to recruiters>",
      "what_they_have": "<concrete examples of what projects in this category look like on top-company resumes — be specific with real example project names or patterns>",
      "what_you_have": "<honest assessment of whether the candidate has anything close to this — if partial, say so>"
    }}
  ],
  "recommended_projects": [
    {{
      "title": "<specific project name/title to build — make it sound real, not generic>",
      "one_liner": "<one sentence describing what this project does>",
      "why_this_project": "<why this specific project would impress recruiters at top companies for the target role — what gap it fills>",
      "tech_stack": ["<tech1>", "<tech2>", "<tech3>"],
      "difficulty": "<one of: Beginner-friendly | Intermediate | Advanced | Expert>",
      "estimated_time": "<realistic build time, e.g. '2-3 weekends' or '4-6 weeks part-time'>",
      "key_features_to_build": ["<feature/component that demonstrates depth>", "<feature2>", "<feature3>"],
      "resume_bullet_preview": "<what this project's resume bullet would look like once built — with placeholder metrics to fill in>",
      "learning_signal": "<what hiring managers will conclude about you when they see this project>"
    }}
  ]
}}

For project_type_gaps: identify 2-4 categories that top-company applicants for this role commonly showcase but are absent from this resume.
For recommended_projects: recommend 3-4 specific projects to build, ordered by impact. Make them realistic, specific, and tailored to the candidate's existing skill set so they can actually build them.

If no projects section is found, return projects as empty array, overall_project_score as 0, and still provide project_type_gaps and recommended_projects based on the target role."""


def analyze_projects(resume_text: str, target_role: str = "") -> dict:
    prompt = _PROJECT_PROMPT.format(
        resume_text=resume_text[:6000],
        target_role=target_role or "Software Engineer (general)",
    )

    response = _generate_with_fallback(
        prompt,
        types.GenerateContentConfig(response_mime_type="application/json", temperature=0.3),
    )

    try:
        result = json.loads(response.text)
    except json.JSONDecodeError:
        match = re.search(r'\{.*\}', response.text, re.DOTALL)
        result = json.loads(match.group()) if match else {}

    return result


async def stream_career_analysis(resume_text: str, target_role: str = "") -> AsyncIterator[str]:
    entities = extract_entities(resume_text)
    skills = entities.get("skills", [])
    similar_roles = find_similar_roles(
        [target_role] + skills[:5] if target_role else skills,
        top_k=5,
    )

    market_context = _get_market_context(skills, similar_roles)
    market_context_str = _format_market_context_for_prompt(market_context)

    prompt = _STREAM_PROMPT.format(
        skills=", ".join(skills[:15]),
        years=entities.get("years_experience", "Unknown"),
        roles=", ".join(entities.get("roles", [])[:5]),
        education=", ".join(entities.get("education", [])[:3]),
        similar_roles="\n".join(
            f"- {r['role']} (match: {int(r['similarity_score']*100)}%)" for r in similar_roles
        ),
        market_context=market_context_str,
    )

    yield f"data: {json.dumps({'type': 'entities', 'data': entities})}\n\n"
    yield f"data: {json.dumps({'type': 'similar_roles', 'data': similar_roles})}\n\n"
    yield f"data: {json.dumps({'type': 'market_context', 'data': market_context})}\n\n"

    stream_model = "gemini-2.5-flash"
    for candidate in _MODEL_FALLBACKS:
        try:
            _client.models.generate_content(
                model=candidate,
                contents="ping",
                config=types.GenerateContentConfig(max_output_tokens=1),
            )
            stream_model = candidate
            break
        except (ServerError, ClientError) as e:
            if e.code in (429, 503):
                print(f"[gemini stream] {candidate} returned {e.code}, trying next...")
                continue
            raise

    async for chunk in await _client.aio.models.generate_content_stream(
        model=stream_model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.4),
    ):
        if chunk.text:
            yield f"data: {json.dumps({'type': 'text', 'data': chunk.text})}\n\n"

    yield "data: [DONE]\n\n"
