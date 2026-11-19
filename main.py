import os
import shutil
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine, String, Text, DateTime, select, or_
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

BASE_DIR = Path(__file__).resolve().parent

# Support for Vercel Serverless environment (read-only filesystem handling)
if os.environ.get("VERCEL"):
    DB_FILE = Path("/tmp/dev_graveyard.db")
    ORIG_DB = BASE_DIR / "dev_graveyard.db"
    if not DB_FILE.exists() and ORIG_DB.exists():
        shutil.copy(ORIG_DB, DB_FILE)
    DATABASE_URL = f"sqlite:///{DB_FILE}"
else:
    DATABASE_URL = f"sqlite:///{BASE_DIR / 'dev_graveyard.db'}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

class Project(Base):
    __tablename__ = "projects"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text)
    tech_stack: Mapped[str] = mapped_column(String(250), default="")
    repo_url: Mapped[str] = mapped_column(String(500), default="")
    status: Mapped[str] = mapped_column(String(30), default="Orphaned")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)

app = FastAPI(title="Dev Graveyard")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

def seed_projects():
    """Seeds sample projects spanning Web Development, Machine Learning, and Systems Programming."""
    with SessionLocal() as db:
        existing_count = db.query(Project).count()
        if existing_count < 4:
            sample_projects = [
                Project(
                    title="Campus Event Finder",
                    description="A lightweight web portal for university students to publish, discover, and RSVP to campus tech workshops and cultural events.",
                    tech_stack="Python, FastAPI, SQLite, Jinja2",
                    repo_url="https://github.com/example/campus-event-finder",
                    status="Orphaned"
                ),
                Project(
                    title="Study Buddy Task Planner",
                    description="Minimalist collaborative task manager and study session scheduler built for university peer study groups.",
                    tech_stack="HTML, CSS, JavaScript, LocalStorage",
                    repo_url="https://github.com/example/study-buddy",
                    status="Orphaned"
                ),
                Project(
                    title="Local Student Skill Exchange",
                    description="A peer-to-peer peer tutoring exchange platform matching students offering programming help with peer mentors.",
                    tech_stack="Django, PostgreSQL, Tailwind",
                    repo_url="https://github.com/example/student-skill-exchange",
                    status="Adopted"
                ),
                Project(
                    title="PyTorch Real-Time Edge Detector",
                    description="Computer vision pipeline using a lightweight CNN architecture for low-latency edge and boundary detection on mobile devices.",
                    tech_stack="Python, PyTorch, OpenCV, NumPy",
                    repo_url="https://github.com/example/pytorch-edge-detector",
                    status="Orphaned"
                ),
                Project(
                    title="Speech-to-Notes Audio Summarizer",
                    description="Lecture recording transcription and NLP pipeline utilizing OpenAI Whisper and transformer summarization.",
                    tech_stack="Python, Whisper API, HuggingFace, FastAPI",
                    repo_url="https://github.com/example/lecture-audio-summarizer",
                    status="Adopted"
                ),
                Project(
                    title="Rust In-Memory Virtual File System",
                    description="High-performance, thread-safe POSIX-compatible virtual file system and block cache implemented in Rust.",
                    tech_stack="Rust, Systems Programming, POSIX, Concurrency",
                    repo_url="https://github.com/example/rust-tiny-vfs",
                    status="Orphaned"
                ),
                Project(
                    title="C++ IoT Network Packet Sniffer",
                    description="Lightweight packet parsing engine and protocol analyzer written in modern C++ with minimal memory footprint.",
                    tech_stack="C++20, PCAP, Systems Programming, Sockets",
                    repo_url="https://github.com/example/cpp-packet-sniffer",
                    status="Orphaned"
                ),
            ]
            
            # If empty, add all; if only old 3 exist, add the additional ones
            existing_titles = set(db.scalars(select(Project.title)).all())
            for p in sample_projects:
                if p.title not in existing_titles:
                    db.add(p)
            db.commit()

seed_projects()

def filter_projects(db, q: str = "", status: str = ""):
    stmt = select(Project)
    if q and q.strip():
        term = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Project.title.ilike(term),
                Project.description.ilike(term),
                Project.tech_stack.ilike(term)
            )
        )
    if status in ("Orphaned", "Adopted"):
        stmt = stmt.where(Project.status == status)
    return list(db.scalars(stmt.order_by(Project.created_at.desc())).all())

@app.get("/", response_class=HTMLResponse)
def home(request: Request, q: str = "", status: str = ""):
    with SessionLocal() as db:
        projects = filter_projects(db, q, status)
        total = db.query(Project).count()
        orphaned = db.query(Project).filter(Project.status == "Orphaned").count()
        adopted = db.query(Project).filter(Project.status == "Adopted").count()

    # If requested by HTMX live-search, return only the rendered project grid partial
    if request.headers.get("HX-Request") and not request.headers.get("HX-Boosted"):
        return templates.TemplateResponse(
            request=request,
            name="partials/project_grid.html",
            context={"request": request, "projects": projects}
        )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "request": request,
            "projects": projects,
            "q": q,
            "status": status,
            "total": total,
            "orphaned": orphaned,
            "adopted": adopted
        }
    )

@app.get("/projects/search", response_class=HTMLResponse)
def search_projects(request: Request, q: str = "", status: str = ""):
    """Dedicated reactive HTMX search endpoint returning rendered HTML partials."""
    with SessionLocal() as db:
        projects = filter_projects(db, q, status)
    return templates.TemplateResponse(
        request=request,
        name="partials/project_grid.html",
        context={"request": request, "projects": projects}
    )

@app.get("/projects/new", response_class=HTMLResponse)
def new_project(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="new_project.html",
        context={"request": request}
    )

@app.post("/projects/new")
def create_project(
    title: str = Form(...),
    description: str = Form(...),
    tech_stack: str = Form(""),
    repo_url: str = Form("")
):
    with SessionLocal() as db:
        project = Project(
            title=title.strip(),
            description=description.strip(),
            tech_stack=tech_stack.strip(),
            repo_url=repo_url.strip(),
            status="Orphaned"
        )
        db.add(project)
        db.commit()
    return RedirectResponse("/", status_code=303)

@app.get("/projects/{project_id}", response_class=HTMLResponse)
def project_detail(request: Request, project_id: int):
    with SessionLocal() as db:
        project = db.get(Project, project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
    return templates.TemplateResponse(
        request=request,
        name="project_detail.html",
        context={"request": request, "project": project}
    )

@app.post("/projects/{project_id}/adopt")
def adopt_project(project_id: int):
    with SessionLocal() as db:
        project = db.get(Project, project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        project.status = "Adopted"
        db.commit()
    return RedirectResponse(f"/projects/{project_id}", status_code=303)

@app.post("/projects/{project_id}/reopen")
def reopen_project(project_id: int):
    with SessionLocal() as db:
        project = db.get(Project, project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        project.status = "Orphaned"
        db.commit()
    return RedirectResponse(f"/projects/{project_id}", status_code=303)
