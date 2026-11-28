# DevPilot AI

A codebase intelligence tool that scans Python projects and reports their structure.

## Features

- Finds all Python files (skips venv, .git, etc.)
- Counts functions, classes, and lines
- Lists imports per file
- Shows folder structure as a tree
- Folder-wise summary (`--by-folder`)
- Exports a JSON report (`--json`)

## Setup

```
git clone https://github.com/<dev937973-collab>/DevPilot-AI.git
cd DevPilot-AI
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```
python main.py <project-folder>
python main.py <project-folder> --exclude-tests
python main.py <project-folder> --by-folder
python main.py <project-folder> --json report.json
```

## Example output

```
Files:     5
Functions: 6
Classes:   0
Lines:     134
```

## Run tests

```
python -m pytest
```

## Roadmap

- [x] Week 1: Scanner, analyzer, report
- [ ] Week 2: Dependency graph, architecture report
- [ ] Week 3: AI explanations and Q&A