"""
Knowledge Graph built with NetworkX from all scraped items.

Nodes:
  skill:<name>  — a technology / skill
  role:<name>   — a job role (from job postings only)

Edges:
  requires      — role → skill (weight = times skill appears in that role's JDs)
  co_occurs     — skill ↔ skill (weight = times they appear in same item, min 2)

No LLM calls — pure graph analytics on scraped signal.
"""
import json
import os
from collections import defaultdict
from typing import Optional

import networkx as nx

GRAPH_PATH = os.environ.get("GRAPH_PATH", "/tmp/skill_knowledge_graph.json")


class KnowledgeGraph:
    def __init__(self):
        self.G: nx.Graph = nx.Graph()

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def build_from_items(self, items) -> None:
        """Merge new scraped items into the existing graph (accumulates over time)."""
        role_skill_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        cooccur: dict[tuple, int] = defaultdict(int)
        skill_source: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

        for item in items:
            skills = item.skills
            ctype = item.content_type

            for skill in skills:
                skill_source[skill][ctype] += 1

            for i, s1 in enumerate(skills):
                for s2 in skills[i + 1:]:
                    pair = tuple(sorted([s1, s2]))
                    cooccur[pair] += 1

            if item.content_type == "job" and item.role:
                for skill in skills:
                    role_skill_counts[item.role.strip()][skill] += 1

        # Merge skill nodes — increment existing counts
        all_skills: set[str] = set()
        for item in items:
            all_skills.update(item.skills)

        for skill in all_skills:
            src = skill_source.get(skill, {})
            node_id = f"skill:{skill}"
            if node_id in self.G:
                d = self.G.nodes[node_id]
                self.G.nodes[node_id].update({
                    "total_mentions": d.get("total_mentions", 0) + sum(src.values()),
                    "in_jobs":     d.get("in_jobs", 0)     + src.get("job", 0),
                    "in_blogs":    d.get("in_blogs", 0)    + src.get("blog", 0),
                    "in_posts":    d.get("in_posts", 0)    + src.get("post", 0),
                    "in_repos":    d.get("in_repos", 0)    + src.get("repo", 0),
                    "in_comments": d.get("in_comments", 0) + src.get("comment", 0),
                })
            else:
                self.G.add_node(
                    node_id,
                    node_type="skill",
                    name=skill,
                    total_mentions=sum(src.values()),
                    in_jobs=src.get("job", 0),
                    in_blogs=src.get("blog", 0),
                    in_posts=src.get("post", 0),
                    in_repos=src.get("repo", 0),
                    in_comments=src.get("comment", 0),
                )

        # Merge role nodes + requires edges
        for role, skill_counts in role_skill_counts.items():
            role_id = f"role:{role}"
            if role_id not in self.G:
                self.G.add_node(role_id, node_type="role", name=role)
            for skill, count in skill_counts.items():
                skill_id = f"skill:{skill}"
                if self.G.has_edge(role_id, skill_id):
                    self.G[role_id][skill_id]["weight"] += count
                else:
                    self.G.add_edge(role_id, skill_id, edge_type="requires", weight=count)

        # Merge co-occurrence edges
        for (s1, s2), count in cooccur.items():
            n1, n2 = f"skill:{s1}", f"skill:{s2}"
            if self.G.has_edge(n1, n2):
                self.G[n1][n2]["weight"] += count
            elif count >= 2:
                self.G.add_edge(n1, n2, edge_type="co_occurs", weight=count)

        print(
            f"[KnowledgeGraph] Merged: {self.G.number_of_nodes()} nodes, "
            f"{self.G.number_of_edges()} edges"
        )

    def trim(self, max_skill_nodes: int = 600) -> None:
        """Remove the lowest-mention skill nodes when graph exceeds max_skill_nodes."""
        skill_nodes = [
            (n, self.G.nodes[n].get("total_mentions", 0))
            for n, d in self.G.nodes(data=True)
            if d.get("node_type") == "skill"
        ]
        if len(skill_nodes) <= max_skill_nodes:
            return

        skill_nodes.sort(key=lambda x: x[1])
        to_remove = [n for n, _ in skill_nodes[:len(skill_nodes) - max_skill_nodes]]
        self.G.remove_nodes_from(to_remove)
        print(f"[KnowledgeGraph] Trimmed {len(to_remove)} low-signal skill nodes")

    # ------------------------------------------------------------------
    # Persistence (version-safe, no nx.node_link_data dependency)
    # ------------------------------------------------------------------

    def save(self) -> None:
        nodes = [{"id": n, **self.G.nodes[n]} for n in self.G.nodes()]
        edges = [
            {"u": u, "v": v, **d}
            for u, v, d in self.G.edges(data=True)
        ]
        with open(GRAPH_PATH, "w", encoding="utf-8") as f:
            json.dump({"nodes": nodes, "edges": edges}, f)
        print(f"[KnowledgeGraph] Saved to {GRAPH_PATH}")

    @classmethod
    def load(cls) -> "KnowledgeGraph":
        kg = cls()
        if not os.path.exists(GRAPH_PATH):
            return kg
        with open(GRAPH_PATH, encoding="utf-8") as f:
            data = json.load(f)
        for node in data.get("nodes", []):
            node_id = node.pop("id")
            kg.G.add_node(node_id, **node)
        for edge in data.get("edges", []):
            u = edge.pop("u")
            v = edge.pop("v")
            kg.G.add_edge(u, v, **edge)
        return kg

    # ------------------------------------------------------------------
    # Analytics
    # ------------------------------------------------------------------

    def stats(self) -> dict:
        if self.G.number_of_nodes() == 0:
            return {"nodes": 0, "edges": 0, "skill_nodes": 0, "role_nodes": 0}

        skill_nodes = [
            (d["name"], d.get("total_mentions", 0))
            for _, d in self.G.nodes(data=True)
            if d.get("node_type") == "skill"
        ]
        role_nodes = [
            n for n, d in self.G.nodes(data=True) if d.get("node_type") == "role"
        ]

        top_skills = sorted(skill_nodes, key=lambda x: x[1], reverse=True)[:15]

        cooccur_edges = [
            (u, v, d["weight"])
            for u, v, d in self.G.edges(data=True)
            if d.get("edge_type") == "co_occurs"
        ]
        top_pairs = sorted(cooccur_edges, key=lambda x: x[2], reverse=True)[:10]

        # Trending skills: high blog/post/repo mentions relative to job mentions
        # (appearing in community content but maybe under-represented in JDs)
        trending = []
        for n, d in self.G.nodes(data=True):
            if d.get("node_type") != "skill":
                continue
            community = d.get("in_blogs", 0) + d.get("in_posts", 0) + d.get("in_repos", 0)
            jobs = d.get("in_jobs", 0)
            if community >= 3:
                trending.append((d["name"], community, jobs))
        trending.sort(key=lambda x: x[1], reverse=True)

        return {
            "nodes": self.G.number_of_nodes(),
            "edges": self.G.number_of_edges(),
            "skill_nodes": len(skill_nodes),
            "role_nodes": len(role_nodes),
            "top_skills_by_mentions": [
                {"skill": s, "mentions": m} for s, m in top_skills
            ],
            "top_cooccurring_pairs": [
                {
                    "skill1": u.split(":", 1)[1],
                    "skill2": v.split(":", 1)[1],
                    "count": w,
                }
                for u, v, w in top_pairs
            ],
            "trending_in_community": [
                {"skill": name, "community_mentions": cm, "job_mentions": jm}
                for name, cm, jm in trending[:10]
            ],
        }

    def skill_neighbors(self, skill_name: str) -> dict:
        """Return all direct connections for a given skill."""
        node_id = f"skill:{skill_name}"
        if node_id not in self.G:
            # Try case-insensitive fallback
            for n in self.G.nodes():
                if n.lower() == node_id.lower():
                    node_id = n
                    break
            else:
                return {"error": f"Skill '{skill_name}' not in graph"}

        node_data = self.G.nodes[node_id]
        neighbors = []
        for neighbor in self.G.neighbors(node_id):
            nd = self.G.nodes[neighbor]
            ed = self.G[node_id][neighbor]
            neighbors.append({
                "node_id": neighbor,
                "name": nd.get("name", neighbor),
                "type": nd.get("node_type", "unknown"),
                "edge_type": ed.get("edge_type", ""),
                "weight": ed.get("weight", 1),
            })

        neighbors.sort(key=lambda x: x["weight"], reverse=True)
        return {
            "skill": skill_name,
            "total_mentions": node_data.get("total_mentions", 0),
            "breakdown": {
                "jobs": node_data.get("in_jobs", 0),
                "blogs": node_data.get("in_blogs", 0),
                "posts": node_data.get("in_posts", 0),
                "repos": node_data.get("in_repos", 0),
                "comments": node_data.get("in_comments", 0),
            },
            "connections": neighbors[:25],
        }

    def export_for_viz(self, max_skill_nodes: int = 120) -> dict:
        """
        Export graph as D3.js-compatible node-link JSON.
        Limits to top N skills by mentions to keep the viz readable.
        """
        top_skills = sorted(
            [
                (n, d)
                for n, d in self.G.nodes(data=True)
                if d.get("node_type") == "skill"
            ],
            key=lambda x: x[1].get("total_mentions", 0),
            reverse=True,
        )[:max_skill_nodes]

        included: set[str] = {n for n, _ in top_skills}
        # Always include all role nodes
        for n, d in self.G.nodes(data=True):
            if d.get("node_type") == "role":
                included.add(n)

        nodes = []
        for n in included:
            d = self.G.nodes[n]
            nodes.append({
                "id": n,
                "label": d.get("name", n),
                "type": d.get("node_type", "unknown"),
                "size": d.get("total_mentions", 1),
                "in_jobs": d.get("in_jobs", 0),
                "in_community": (
                    d.get("in_blogs", 0)
                    + d.get("in_posts", 0)
                    + d.get("in_repos", 0)
                ),
            })

        edges = []
        for u, v, d in self.G.edges(data=True):
            if u in included and v in included:
                edges.append({
                    "source": u,
                    "target": v,
                    "type": d.get("edge_type", ""),
                    "weight": d.get("weight", 1),
                })

        return {
            "nodes": nodes,
            "edges": edges,
            "meta": {
                "total_nodes": len(nodes),
                "total_edges": len(edges),
            },
        }

    def gap_analysis(self, candidate_skills: list[str], role_name: Optional[str] = None) -> dict:
        """
        Find skills a candidate is missing compared to:
        - a specific role (if role_name given)
        - or the most common skills in the graph overall
        """
        candidate_set = {s.lower() for s in candidate_skills}

        if role_name:
            role_id = f"role:{role_name}"
            if role_id not in self.G:
                # fuzzy match
                for n in self.G.nodes():
                    if n.startswith("role:") and role_name.lower() in n.lower():
                        role_id = n
                        break

            if role_id in self.G:
                required = [
                    {
                        "skill": self.G.nodes[nb].get("name", nb),
                        "importance": self.G[role_id][nb].get("weight", 1),
                    }
                    for nb in self.G.neighbors(role_id)
                    if self.G.nodes[nb].get("node_type") == "skill"
                ]
                required.sort(key=lambda x: x["importance"], reverse=True)
                missing = [
                    r for r in required
                    if r["skill"].lower() not in candidate_set
                ]
                present = [
                    r for r in required
                    if r["skill"].lower() in candidate_set
                ]
                return {
                    "role": role_name,
                    "matched_skills": present,
                    "missing_skills": missing,
                    "match_pct": round(len(present) / max(len(required), 1) * 100, 1),
                }

        # Fallback: compare against top global skills
        top = sorted(
            [
                (d["name"], d.get("total_mentions", 0))
                for _, d in self.G.nodes(data=True)
                if d.get("node_type") == "skill"
            ],
            key=lambda x: x[1], reverse=True,
        )[:30]
        missing = [s for s, _ in top if s.lower() not in candidate_set]
        return {
            "role": "market_average",
            "top_market_skills": [s for s, _ in top],
            "missing_from_top_30": missing,
        }
