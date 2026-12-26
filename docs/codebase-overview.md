# Prep-Period Codebase Overview

This document describes the current application, its technology stack, workflows, and repository organization. Agent requirements and coding constraints live in [AGENTS.md](../AGENTS.md); the product workflow is described in [product-workflow.md](./product-workflow.md).

## Project overview

Prep-Period is an AI-assisted lesson planning app for secondary teachers, focused on generating math lessons with teacher-facing guidance and student-facing tasks. It is a learning-focused portfolio project, with an architecture intended to stay understandable and modular.

The app currently includes:

- Lesson generation from topic, grade, duration, and learning outcomes
- Teacher and student lesson views
- Saved lesson history
- Lesson history and skills/problem library
- A reusable skills/problem library
- Structured math problems stored as data rather than only free-form text

## Technology stack

### Frontend

- React
- TypeScript
- Vite
- Axios
- MUI
- React Router

### Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- SQLite

### AI layer

- Ollama for local LLM inference
- Structured JSON lesson output

The backend uses Ollama to generate structured lesson data and persists saved lessons in SQLite. The lesson prompt is organized under `backend/app/llm/prompts/`. The streaming route repairs common LaTeX escape issues and parses the response before returning an unsaved lesson draft.

## Repository structure

```text
prep-period/
├── AGENTS.md
├── README.md
├── .github/
│   └── agents/
│       └── prep-period helper.agent.md
├── docs/
│   ├── codebase-overview.md
│   ├── product-workflow.md
│   └── routes_map.md
├── backend/
│   ├── app/
│   │   ├── database/
│   │   ├── llm/
│   │   │   └── prompts/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── services/
│   │   └── validation/
│   └── tests/
├── frontend/
│   ├── package.json
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   │   ├── create/
│   │   │   ├── edit/
│   │   │   ├── items/
│   │   │   ├── print/
│   │   │   └── view/
│   │   ├── pages/
│   │   └── types/
│   └── vite.config.ts
```

## Application workflows

### Lesson generation

Teachers request a structured lesson using:

- Topic
- Grade
- Duration
- Learning outcomes
- Optional sections and word-problem preference

The frontend uses `POST /lessons/stream` for incremental AI response handling and `POST /lessons/save` to save a lesson. `POST /lessons` is a legacy backend endpoint.

### Lesson data

A lesson includes:

- `title`
- `objectives`
- `prior_knowledge`
- `materials`
- `activities`

Each activity contains teacher guidance and problem sets. Each problem set contains a question, instructions, problems, skills, and optional difficulty and problem type. Problems contain problem text, solution, explanation, and optional validation status. Lessons may also include a worksheet.

Generated student-facing instructions and problem text may contain LaTeX math delimited with `$...$` or `$$...$$`. The frontend `MathText` component renders this content with `remark-math` and KaTeX in student and teacher lesson views and the skill problem view.

### Teacher and student views

The frontend presents separate teacher and student views of the same generated lesson:

- `TeacherLessonView` presents teacher instructions and guidance.
- `StudentLessonView` presents lesson activities and student work.

The lesson editor keeps a single lesson object and updates it through the API instead of creating duplicate lesson sources.

### Lesson history and management

The app supports listing saved lessons, selecting an individual lesson, deleting one lesson, and clearing the full lesson history.

### Skills and problem library

The reusable problem library supports adding problems, browsing by skill tag, searching by skill or problem text, and retaining problem metadata such as skills and instructions.

### Solution validation

Solution checkers are in `backend/app/validation/`, with a lesson-level helper in `lesson_service.py`. Lesson generation does not currently call that helper.

## Code organization

### Frontend responsibilities

The frontend collects user inputs, renders generated lessons, manages lesson history state, supports lesson editing, browses reusable math problems, and renders inline and display math.

Key files:

- [App.tsx](../frontend/src/App.tsx)
- [GenerateLesson.tsx](../frontend/src/pages/GenerateLesson.tsx)
- [History.tsx](../frontend/src/pages/History.tsx)
- [Reflection.tsx](../frontend/src/pages/Reflection.tsx) - under-construction page
- [SkillsLibrary.tsx](../frontend/src/pages/SkillsLibrary.tsx)
- [lesson.ts](../frontend/src/types/lesson.ts)
- [MathText.tsx](../frontend/src/components/MathText.tsx)

### Backend responsibilities

The backend provides FastAPI routes, lesson generation orchestration, database persistence, Pydantic validation, Ollama prompt construction, and problem storage.

Key files:

- [main.py](../backend/app/main.py)
- [lessons.py](../backend/app/routers/lessons.py)
- [lesson_service.py](../backend/app/services/lesson_service.py)
- [lesson.py](../backend/app/models/lesson.py)
- [models.py](../backend/app/database/models.py)
- [lesson_prompt.py](../backend/app/llm/prompts/lesson_prompt.py)
- [latex_rules.py](../backend/app/llm/prompts/latex_rules.py)
- [json_repair.py](../backend/app/llm/json_repair.py)
- [ollama_client.py](../backend/app/llm/ollama_client.py)

## Current architecture at a glance

```text
React frontend
  -> lesson generation
  -> teacher/student lesson views
  -> lesson history
  -> skills library
  -> saved math problems

FastAPI backend
  -> AI lesson generation via Ollama
  -> structured lesson schema validation
  -> SQLite persistence
  -> problem storage
```

Frontend math rendering uses React Markdown, `remark-math`, and KaTeX. Backend prompt modules define lesson structure and LaTeX rules; `json_repair.py` handles common LaTeX escape issues in streamed responses.
