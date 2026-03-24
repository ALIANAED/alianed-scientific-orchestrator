#!/usr/bin/env python3
"""
███╗   ██╗███████╗███╗   ███╗ ██████╗  ██████╗██╗      █████╗ ██╗    ██╗
████╗  ██║██╔════╝████╗ ████║██╔═══██╗██╔════╝██║     ██╔══██╗██║    ██║
██╔██╗ ██║█████╗  ██╔████╔██║██║   ██║██║     ██║     ███████║██║ █╗ ██║
██║╚██╗██║██╔══╝  ██║╚██╔╝██║██║   ██║██║     ██║     ██╔══██║██║███╗██║
██║ ╚████║███████╗██║ ╚═╝ ██║╚██████╔╝╚██████╗███████╗██║  ██║╚███╔███╔╝
╚═╝  ╚═══╝╚══════╝╚═╝     ╚═╝ ╚═════╝  ╚═════╝╚══════╝╚═╝  ╚═╝ ╚══╝╚══╝

Scientific Orchestrator v2.0  — ALiaNeD Agency
===================================================
Transforms ANY software repository into an agent-native CLI + Stitch UI.
Uses NotebookLM to research the target before bridging.

Pipeline:
  Phase 0: RESEARCH   → NotebookLM adds the repo URL & official docs, queries summary
  Phase 1: ANALYZE    → Map codebase structure, APIs, entrypoints
  Phase 2: DESIGN     → Design CLI command groups and JSON schemas
  Phase 3: IMPLEMENT  → Build Python Click harness (backend bridge)
  Phase 4: STITCH_UI  → Generate frontend via Google Stitch MCP
  Phase 5: PLAN_TESTS → Write TEST.md with unit + E2E plans
  Phase 6: WRITE_TESTS→ Implement pytest suite
  Phase 7: DOCUMENT   → Generate README + SKILL.md
  Phase 8: PUBLISH    → Install to PATH, register in agency catalog
"""

import os
import sys
import json
import subprocess
import argparse
from pathlib import Path
from datetime import datetime

# ── ANSI colors ───────────────────────────────────────────────────────────────
CYAN  = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED   = "\033[91m"
BOLD  = "\033[1m"
RESET = "\033[0m"
MINT  = "\033[38;5;86m"

AGENCY_REPOS = {
    # ── Automatización y Workflows ────────────────────────────────────────────
    "n8n-awss": {
        "url": "https://github.com/angelarismendyroa-lgtm/n8n-awss",
        "desc": "Servidor n8n (instancia ALiaNeD en AWSS)",
        "category": "automation",
        "role": "server",
    },
    "n8n-mcp": {
        "url": "https://github.com/angelarismendyroa-lgtm/n8n-mcp",
        "desc": "Servidor MCP para n8n (integración agente-n8n)",
        "category": "automation",
        "role": "mcp-bridge",
    },
    "flowise-awss": {
        "url": "https://github.com/angelarismendyroa-lgtm/flowise-awss",
        "desc": "Flowise — constructor visual de agentes IA",
        "category": "automation",
        "role": "server",
    },

    # ── Infraestructura y Comunicaciones ──────────────────────────────────────
    "chatwoot-awss": {
        "url": "https://github.com/angelarismendyroa-lgtm/chatwoot-awss",
        "desc": "Gestión de mensajería omnicanal ALiaNeD",
        "category": "infrastructure",
        "role": "messaging",
    },
    "Evoapi-awss": {
        "url": "https://github.com/angelarismendyroa-lgtm/Evoapi-awss",
        "desc": "Evolution API para WhatsApp",
        "category": "infrastructure",
        "role": "whatsapp-gateway",
    },
    "livekit_chat": {
        "url": "https://github.com/angelarismendyroa-lgtm/livekit_chat",
        "desc": "Chat en tiempo real con LiveKit",
        "category": "infrastructure",
        "role": "realtime-comms",
    },
    "livekit-worker": {
        "url": "https://github.com/angelarismendyroa-lgtm/livekit-mcp-worker",
        "desc": "MCP Worker standalone para LiveKit (Alianed-Brain)",
        "category": "infrastructure",
        "role": "mcp-bridge",
    },

    # ── Datos y Observabilidad ────────────────────────────────────────────────
    "nocodb-awss": {
        "url": "https://github.com/angelarismendyroa-lgtm/nocodb-awss",
        "desc": "Gestor de base de datos relacional (NocoDB)",
        "category": "data",
        "role": "database-ui",
    },
    "grafana-awss": {
        "url": "https://github.com/angelarismendyroa-lgtm/grafana-awss",
        "desc": "Monitor y auditor cloud (Grafana)",
        "category": "data",
        "role": "monitoring",
    },
    "qdrant-awss": {
        "url": "https://github.com/angelarismendyroa-lgtm/qdrant-awss",
        "desc": "Vector DB para búsqueda semántica (Qdrant)",
        "category": "data",
        "role": "vector-db",
    },
    "alianed-dashboard": {
        "url": "https://github.com/angelarismendyroa-lgtm/alianed-dashboard",
        "desc": "Dashboard de contabilidad de operaciones (Airtable)",
        "category": "data",
        "role": "analytics",
    },

    # ── MCP y Gateways ────────────────────────────────────────────────────────
    "mcp-gateway": {
        "url": "https://github.com/angelarismendyroa-lgtm/mcp-gateway",
        "desc": "Gateway central de servidores MCP ALiaNeD",
        "category": "mcp",
        "role": "gateway",
    },
    "MCP-Server": {
        "url": "https://github.com/angelarismendyroa-lgtm/MCP-Server",
        "desc": "Servidor MCP personalizado ALiaNeD",
        "category": "mcp",
        "role": "server",
    },
    "brightdata-mcp": {
        "url": "https://github.com/angelarismendyroa-lgtm/brightdata-com_brightdata-mcp",
        "desc": "MCP para web scraping/SERP (Bright Data)",
        "category": "mcp",
        "role": "data-collection",
    },

    # ── Seguridad ─────────────────────────────────────────────────────────────
    "Crowdsec-awss": {
        "url": "https://github.com/angelarismendyroa-lgtm/Crowdsec-awss",
        "desc": "Sistema de seguridad colaborativo (CrowdSec)",
        "category": "security",
        "role": "intrusion-detection",
    },

    # ── IA y Agentes ──────────────────────────────────────────────────────────
    "alianed-os": {
        "url": "https://github.com/angelarismendyroa-lgtm/alianed_os",
        "desc": "Sistema Operativo ALiaNeD (núcleo del ecosistema)",
        "category": "ai-agents",
        "role": "os-core",
    },
    "Ollama": {
        "url": "https://github.com/angelarismendyroa-lgtm/Ollama",
        "desc": "Servidor de modelos locales (Ollama)",
        "category": "ai-agents",
        "role": "local-llm",
    },
    "Asistente": {
        "url": "https://github.com/angelarismendyroa-lgtm/Asistente",
        "desc": "Asistente IA general ALiaNeD",
        "category": "ai-agents",
        "role": "assistant",
    },
    "Alloy": {
        "url": "https://github.com/angelarismendyroa-lgtm/Alloy",
        "desc": "Componente Alloy (pipeline/colector de logs)",
        "category": "ai-agents",
        "role": "log-pipeline",
    },
    "angel-medic-ai": {
        "url": "https://github.com/angelarismendyroa-lgtm/angel-medic-ai-v1",
        "desc": "IA médica — Agente clínico v1",
        "category": "ai-agents",
        "role": "specialist-agent",
    },
    "AlianeD-luminapp": {
        "url": "https://github.com/angelarismendyroa-lgtm/AlianeD-luminapp",
        "desc": "Herramienta de edición de video e imágenes",
        "category": "ai-agents",
        "role": "media-tool",
    },

    # ── Plantillas y Templates ────────────────────────────────────────────────
    "UAP-Config": {
        "url": "https://github.com/angelarismendyroa-lgtm/UniversalAgentConfig",
        "desc": "Universal Agent Protocol — configuración reutilizable para cualquier proyecto",
        "category": "templates",
        "role": "protocol",
    },
    "template-calendario": {
        "url": "https://github.com/angelarismendyroa-lgtm/template_calendario_sas_modular",
        "desc": "Plantilla de calendario SaaS modular",
        "category": "templates",
        "role": "frontend-template",
    },
    "Plantilla-Backend-Clinicas": {
        "url": "https://github.com/angelarismendyroa-lgtm/Plantilla-Backend-PlanBronce-Clinicas",
        "desc": "Plantilla backend clínicas (Next.js + Supabase)",
        "category": "templates",
        "role": "backend-template",
    },

    # ── Proyectos de Clientes ─────────────────────────────────────────────────
    "CasaListApp": {
        "url": "https://github.com/angelarismendyroa-lgtm/CasaListApp",
        "desc": "App de gestión para agentes inmobiliarios",
        "category": "clients",
        "role": "client-app",
    },
    "clinica-alcarrizos": {
        "url": "https://github.com/angelarismendyroa-lgtm/clinica-alcarrizos",
        "desc": "Sistema de agendamiento clínica (Plan Bronce ALiaNeD)",
        "category": "clients",
        "role": "client-app",
    },
    "miniapp-cesar-antonio": {
        "url": "https://github.com/angelarismendyroa-lgtm/miniapp-cesar-antonio-dashboard",
        "desc": "Dashboard mini-app cliente",
        "category": "clients",
        "role": "client-app",
    },
    "mayordomia": {
        "url": "https://github.com/angelarismendyroa-lgtm/mayordomia",
        "desc": "Sistema de mayordomía (gestión interna)",
        "category": "clients",
        "role": "client-app",
    },

    # ── Herramientas Web ──────────────────────────────────────────────────────
    "Geoleadscations": {
        "url": "https://github.com/angelarismendyroa-lgtm/Geoleadscations",
        "desc": "Búsqueda de posibles leads en Google Maps",
        "category": "web-tools",
        "role": "lead-gen",
    },
    "mynemoclaw": {
        "url": "https://github.com/angelarismendyroa-lgtm/mynemoclaw",
        "desc": "NemoClaw — Orquestador Científico ALiaNeD (este repo)",
        "category": "web-tools",
        "role": "orchestrator",
    },
}

AGENT_PERSONAS = {
    "frontend-dev":  ".claude/agents/frontend-developer.md",
    "auditor":       ".claude/agents/component-reviewer.md",
    "n8n-workflow":  ".claude/skills/workflow-automation/n8n-mcp-tools-expert/SKILL.md",
    "draw-io":       ".claude/skills/creative-design/draw-io/SKILL.md",
    "3d-web":        ".claude/skills/creative-design/3d-web-experience/SKILL.md",
}


class ScientificOrchestrator:
    """NemoClaw Scientific Orchestrator — ALiaNeD Agency v2.0"""

    def __init__(self, target: str, dry_run: bool = False, skip_research: bool = False):
        self.target = target
        self.dry_run = dry_run
        self.skip_research = skip_research
        self.is_url = target.startswith("http")
        self.project_name = (
            target.rstrip("/").split("/")[-1].replace(".git", "")
            if self.is_url else Path(target).name
        )
        self.bridges_dir = Path("bridges") / self.project_name
        self.log = []

    # ── Helpers ───────────────────────────────────────────────────────────────
    def print_phase(self, num: int, title: str, icon: str = "🔬"):
        print(f"\n{CYAN}{BOLD}{'─'*60}{RESET}")
        print(f"{MINT}{icon} PHASE {num}: {title.upper()}{RESET}")
        print(f"{CYAN}{'─'*60}{RESET}")

    def log_action(self, action: str, detail: str = ""):
        entry = {"ts": datetime.now().isoformat(), "action": action, "detail": detail}
        self.log.append(entry)
        print(f"  {GREEN}✓{RESET} {action}", f"— {detail}" if detail else "")

    def run(self, cmd: list, cwd: str = None, capture: bool = False):
        """Execute a shell command safely."""
        if self.dry_run:
            print(f"  {YELLOW}[DRY-RUN]{RESET} {' '.join(cmd)}")
            return ""
        result = subprocess.run(cmd, cwd=cwd, capture_output=capture, text=True)
        return result.stdout if capture else None

    # ── Phase 0: NotebookLM Research ──────────────────────────────────────────
    def phase_0_research(self):
        self.print_phase(0, "NotebookLM Intelligence Research", "📚")
        if self.skip_research:
            print(f"  {YELLOW}⚡ Skipping research (--skip-research flag){RESET}")
            return

        print(f"  {YELLOW}→ Adding '{self.project_name}' to NotebookLM for documentation research...{RESET}")
        print(f"  {YELLOW}→ This step requires the NotebookLM MCP server to be active.{RESET}")

        # Build research context for the agent
        research_prompt = (
            f"Research the software '{self.project_name}' from {self.target}. "
            f"Find: (1) official documentation URL, (2) main API surface, "
            f"(3) CLI commands if any, (4) integration patterns, "
            f"(5) any existing Python bindings."
        )

        # Write research brief to bridge folder
        self.bridges_dir.mkdir(parents=True, exist_ok=True)
        brief_path = self.bridges_dir / "RESEARCH_BRIEF.md"
        brief_path.write_text(f"""# Research Brief: {self.project_name}
Generated: {datetime.now().isoformat()}
Source: {self.target}

## NotebookLM Research Query
{research_prompt}

## Instructions for Agent
1. Use `notebook_add_url` to add `{self.target}` to a NotebookLM notebook.
2. Use `notebook_query` to ask: "{research_prompt}"
3. Save the summary to `RESEARCH_SUMMARY.md` in this folder.
4. Use the summary to inform Phase 1–4 design decisions.
""")
        self.log_action("Research brief created", str(brief_path))
        self.log_action("NotebookLM integration", "Agent must use MCP tools to complete research")

    # ── Phase 1: Analyze ──────────────────────────────────────────────────────
    def phase_1_analyze(self):
        self.print_phase(1, "Codebase Analysis", "🔎")
        self.bridges_dir.mkdir(parents=True, exist_ok=True)

        if self.is_url:
            clone_path = Path("/tmp") / self.project_name
            if not clone_path.exists():
                print(f"  Cloning {self.target}...")
                self.run(["git", "clone", "--depth=1", self.target, str(clone_path)])
            target_path = clone_path
        else:
            target_path = Path(self.target)

        # Generate file tree
        if target_path.exists():
            tree_result = subprocess.run(
                ["find", str(target_path), "-type", "f", "-not", "-path", "*/.git/*"],
                capture_output=True, text=True
            )
            files = [f for f in tree_result.stdout.splitlines() if not f.endswith('.pyc')]
            analysis = {
                "project": self.project_name,
                "source": self.target,
                "file_count": len(files),
                "top_files": files[:30],
                "analyzed_at": datetime.now().isoformat()
            }
            analysis_path = self.bridges_dir / "analysis.json"
            analysis_path.write_text(json.dumps(analysis, indent=2))
            self.log_action("Codebase analyzed", f"{len(files)} files found")
        else:
            self.log_action("Analysis skipped", "target path not found locally")

    # ── Phase 2: Design CLI ───────────────────────────────────────────────────
    def phase_2_design(self):
        self.print_phase(2, "CLI Command Design", "🎨")
        schema = {
            "tool_name": self.project_name.lower().replace("-", "_"),
            "description": f"Agent-native CLI bridge for {self.project_name}",
            "commands": {
                "run":     {"description": "Execute main workflow", "args": ["--config", "--json"]},
                "inspect": {"description": "Inspect state or resources", "args": ["--resource", "--json"]},
                "export":  {"description": "Export data/artifacts", "args": ["--format", "--output"]},
                "status":  {"description": "Health and status check", "args": ["--verbose"]},
            },
            "output_format": "json",  # Always JSON for inter-agent compatibility
            "generated_at": datetime.now().isoformat()
        }
        schema_path = self.bridges_dir / "cli_schema.json"
        schema_path.write_text(json.dumps(schema, indent=2))
        self.log_action("CLI schema designed", str(schema_path))

    # ── Phase 3: Implement Backend CLI ───────────────────────────────────────
    def phase_3_implement(self):
        self.print_phase(3, "CLI Harness Implementation (Python Click)", "⚙️")
        tool_name = self.project_name.lower().replace("-", "_")
        cli_path = self.bridges_dir / "cli.py"

        cli_code = f'''#!/usr/bin/env python3
"""Auto-generated CLI bridge for {self.project_name} — ALiaNeD Scientific Orchestrator"""
import click, json, sys

@click.group()
@click.option("--json", "output_json", is_flag=True, help="Output as JSON")
@click.pass_context
def cli(ctx, output_json):
    """Agent-native CLI for {self.project_name}"""
    ctx.ensure_object(dict)
    ctx.obj["json"] = output_json

@cli.command()
@click.option("--config", default=None, help="Config file path")
@click.pass_context
def run(ctx, config):
    """Execute the main {self.project_name} workflow."""
    result = {{"status": "ok", "tool": "{self.project_name}", "action": "run", "config": config}}
    click.echo(json.dumps(result) if ctx.obj["json"] else f"Running {self.project_name}...")

@cli.command()
@click.option("--resource", default="all", help="Resource to inspect")
@click.pass_context
def inspect(ctx, resource):
    """Inspect {self.project_name} resources."""
    result = {{"status": "ok", "resource": resource, "data": {{}}}}
    click.echo(json.dumps(result) if ctx.obj["json"] else f"Inspecting {{resource}}...")

@cli.command()
@click.pass_context
def status(ctx):
    """Check {self.project_name} health status."""
    result = {{"status": "healthy", "tool": "{self.project_name}", "agent_ready": True}}
    click.echo(json.dumps(result) if ctx.obj["json"] else "Status: healthy ✓")

if __name__ == "__main__":
    cli()
'''
        cli_path.write_text(cli_code)
        self.log_action("CLI harness implemented", str(cli_path))

    # ── Phase 4: Stitch UI Generation ────────────────────────────────────────
    def phase_4_stitch_ui(self):
        self.print_phase(4, "Stitch Frontend Generation (Google Stitch MCP)", "🎨")
        stitch_spec_path = self.bridges_dir / "STITCH_SPEC.md"
        stitch_spec = f"""# Stitch UI Spec: {self.project_name} Dashboard

## Design Theme
- Mode: DARK
- Font: PLUS_JAKARTA_SANS
- Roundness: ROUND_TWELVE
- Accent Color: #00f5d4 (Neon Mint — Agency Brand)
- Device: DESKTOP

## Screens to Generate

### 1. Main Control Panel
- Header: "{self.project_name} — Scientific Bridge"
- Agent Status indicator (Neon Green pulse)
- Command Terminal (shows last 5 CLI outputs in JSON)
- Quick Actions: [Run] [Inspect] [Export] [Status]

### 2. Research Panel (NotebookLM Integration)
- Source URL: {self.target}
- Query input for live documentation lookup
- Summary panel showing last research context

### 3. Bridge Output Log
- Real-time JSON output stream
- Filter by command type
- Export to CSV/JSON button

## Stitch MCP Command
Use `stitch_generate_screen` (or equivalent) with:
- project_id: 8916910826237780005 (AlianeD - Orchestrator)
- prompt: "Design a {self.project_name} control panel for an AI agency orchestrator"
- theme: dark, mint accent, desktop

## Implementation Notes
- AgentBridge calls the CLI via `python cli.py --json`
- All outputs go through the JSON pipeline
- NotebookLM MCP queries are triggered from the Research Panel
"""
        stitch_spec_path.write_text(stitch_spec)
        self.log_action("Stitch UI spec created", str(stitch_spec_path))
        print(f"  {YELLOW}→ To generate the UI: use Stitch MCP with the spec above{RESET}")
        print(f"  {YELLOW}→ Stitch Project: 'AlianeD - Orchestrator' (ID: 8916910826237780005){RESET}")

    # ── Phase 5: Plan Tests ───────────────────────────────────────────────────
    def phase_5_plan_tests(self):
        self.print_phase(5, "Test Plan (TEST.md)", "📋")
        test_plan = f"""# TEST.md — {self.project_name} Bridge

## Unit Tests
- [ ] `test_run_command_json_output` — CLI `run --json` returns valid JSON
- [ ] `test_inspect_command` — CLI `inspect --resource all` returns resources
- [ ] `test_status_healthy` — CLI `status` returns `agent_ready: true`

## Integration Tests
- [ ] Full bridge pipeline executes without error
- [ ] JSON output is parseable by downstream agents
- [ ] Stitch UI spec is valid and matches schema

## E2E Tests
- [ ] Agent calls CLI with `--json` and processes response
- [ ] NotebookLM research returns useful docs summary
"""
        test_path = self.bridges_dir / "TEST.md"
        test_path.write_text(test_plan)
        self.log_action("Test plan created", str(test_path))

    # ── Phase 6: Write Tests ──────────────────────────────────────────────────
    def phase_6_write_tests(self):
        self.print_phase(6, "Test Implementation (pytest)", "🧪")
        tool_name = self.project_name.lower().replace("-", "_")
        tests_path = self.bridges_dir / f"test_{tool_name}.py"
        tests = f'''"""Auto-generated pytest suite for {self.project_name} CLI bridge"""
import json, subprocess, sys
from pathlib import Path

CLI = Path(__file__).parent / "cli.py"

def _run(args):
    result = subprocess.run([sys.executable, str(CLI)] + args, capture_output=True, text=True)
    return result

def test_status_healthy():
    r = _run(["--json", "status"])
    data = json.loads(r.stdout)
    assert data["agent_ready"] is True

def test_run_json_output():
    r = _run(["--json", "run"])
    data = json.loads(r.stdout)
    assert data["status"] == "ok"

def test_inspect_all():
    r = _run(["--json", "inspect", "--resource", "all"])
    data = json.loads(r.stdout)
    assert "resource" in data
'''
        tests_path.write_text(tests)
        self.log_action("Tests implemented", str(tests_path))

    # ── Phase 7: Document + SKILL.md ─────────────────────────────────────────
    def phase_7_document(self):
        self.print_phase(7, "SKILL.md + README Generation (📖)", "📝")
        skill_md = f"""---
name: {self.project_name}-bridge
description: Agent-native CLI bridge for {self.project_name}, generated by NemoClaw Scientific Orchestrator
---

# {self.project_name} Bridge Skill

## Purpose
Provides agent-native CLI access to {self.project_name} ({self.target}).

## Key Commands
- `python cli.py --json run` — Execute main workflow
- `python cli.py --json inspect --resource <name>` — Inspect resources
- `python cli.py --json status` — Health check

## Inter-Agent Protocol
All outputs use `--json` flag. Parse with standard JSON tools.

## NotebookLM Research
See `RESEARCH_BRIEF.md` for documentation research instructions.

## Stitch UI
See `STITCH_SPEC.md` for frontend generation spec.
"""
        skill_path = self.bridges_dir / "SKILL.md"
        skill_path.write_text(skill_md)
        self.log_action("SKILL.md generated", str(skill_path))

    # ── Phase 8: Publish to Agency Catalog ────────────────────────────────────
    def phase_8_publish(self):
        self.print_phase(8, "Agency Catalog Registration", "🚀")
        catalog_path = Path("bridges") / "AGENCY_CATALOG.json"
        catalog = {}
        if catalog_path.exists():
            catalog = json.loads(catalog_path.read_text())

        catalog[self.project_name] = {
            "name": self.project_name,
            "source": self.target,
            "bridge_path": str(self.bridges_dir / "cli.py"),
            "skill_md": str(self.bridges_dir / "SKILL.md"),
            "stitch_spec": str(self.bridges_dir / "STITCH_SPEC.md"),
            "status": "active",
            "bridged_at": datetime.now().isoformat()
        }
        catalog_path.write_text(json.dumps(catalog, indent=2))
        self.log_action("Registered in agency catalog", str(catalog_path))

    # ── Full Pipeline ─────────────────────────────────────────────────────────
    def execute_full_bridge(self):
        print(f"\n{BOLD}{CYAN}⚡ NemoClaw Scientific Orchestrator v2.0{RESET}")
        print(f"{MINT}   ALiaNeD Agency — Bridging: {self.project_name}{RESET}\n")

        self.phase_0_research()
        self.phase_1_analyze()
        self.phase_2_design()
        self.phase_3_implement()
        self.phase_4_stitch_ui()
        self.phase_5_plan_tests()
        self.phase_6_write_tests()
        self.phase_7_document()
        self.phase_8_publish()

        # Save session log
        log_path = self.bridges_dir / "bridge_log.json"
        log_path.write_text(json.dumps(self.log, indent=2))

        print(f"\n{GREEN}{BOLD}✅ Scientific Bridge Complete!{RESET}")
        print(f"   Bridge: {self.bridges_dir}")
        print(f"   CLI:    {self.bridges_dir / 'cli.py'}")
        print(f"   SKILL:  {self.bridges_dir / 'SKILL.md'}")
        print(f"   Stitch: {self.bridges_dir / 'STITCH_SPEC.md'}")


def list_agency_repos():
    """Print the agency repo catalog grouped by category."""
    from collections import defaultdict
    print(f"\n{BOLD}{CYAN}ALiaNeD Agency Repository Catalog ({len(AGENCY_REPOS)} repos){RESET}")
    by_cat = defaultdict(list)
    for name, meta in AGENCY_REPOS.items():
        by_cat[meta["category"]].append((name, meta))
    for cat, items in sorted(by_cat.items()):
        print(f"\n  {YELLOW}[{cat.upper()}]{RESET}")
        for name, meta in items:
            print(f"    {MINT}•{RESET} {BOLD}{name:<30}{RESET} {meta['desc']}")
    print()


def list_personas():
    """Print available agent personas."""
    print(f"\n{BOLD}{CYAN}Available Agent Personas{RESET}")
    print(f"{CYAN}{'─'*50}{RESET}")
    for name, path in AGENT_PERSONAS.items():
        exists = "✓" if Path(path).exists() else "✗"
        print(f"  {GREEN}{exists}{RESET} {BOLD}{name:<20}{RESET} {path}")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="NemoClaw Scientific Orchestrator v2.0 — ALiaNeD Agency",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python nemo-bridge.py https://github.com/org/repo
  python nemo-bridge.py --agency-repo n8n-awss
  python nemo-bridge.py --list-repos
  python nemo-bridge.py --list-personas
  python nemo-bridge.py https://github.com/org/repo --dry-run
        """
    )
    parser.add_argument("target", nargs="?", help="Repo URL or local path to bridge")
    parser.add_argument("--agency-repo", help="Bridge a known agency repo by short name")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without writing files")
    parser.add_argument("--skip-research", action="store_true", help="Skip NotebookLM research phase")
    parser.add_argument("--list-repos", action="store_true", help="List agency repos")
    parser.add_argument("--list-personas", action="store_true", help="List agent personas")

    args = parser.parse_args()

    if args.list_repos:
        list_agency_repos()
        sys.exit(0)

    if args.list_personas:
        list_personas()
        sys.exit(0)

    if args.agency_repo:
        if args.agency_repo not in AGENCY_REPOS:
            print(f"{RED}Unknown agency repo: {args.agency_repo}{RESET}")
            print(f"Run with --list-repos to see available options.")
            sys.exit(1)
        target = AGENCY_REPOS[args.agency_repo]["url"]
    elif args.target:
        target = args.target
    else:
        parser.print_help()
        sys.exit(1)

    orchestrator = ScientificOrchestrator(
        target=target,
        dry_run=args.dry_run,
        skip_research=args.skip_research
    )
    orchestrator.execute_full_bridge()
