# SVC BUILDATHON 2026 — Submission Draft

## Primary Problem Statement
Problem Statement 01: AI-Powered Education & Career Intelligence Platform.

## Project Title
CareerForge AI — Evidence-led Career Intelligence.

## Project Overview
CareerForge AI is a student-facing career decision-support prototype. It consolidates declared skills, resume skill signals and public GitHub repository metadata into an explainable career-skill coverage profile. It then turns missing skills into a learning roadmap and provides interview practice and a scenario simulator.

## Problem Statement
Students commonly receive fragmented career guidance: resume feedback, course recommendations, interview preparation and career exploration are separated. Generic recommendations may not account for the student's demonstrated skills or explain what to do next. CareerForge addresses this fragmentation with an evidence-led feedback loop.

## Proposed Solution
The user creates a profile, adds skills, optionally uploads a resume and connects a public GitHub profile. The system extracts skill signals, compares them with curated role skill profiles, highlights gaps and generates a roadmap. Interview practice and scenario simulation help the student revisit progress.

## System Architecture
React-like browser interface implemented with HTML/CSS/JavaScript; FastAPI REST backend; SQLite persistence; PyMuPDF and python-docx for document parsing; GitHub REST API for live public profile/repository metadata. The current prototype is a modular monolithic application. No external generative model is required for its core functionality.

## Technologies and Tools Used
Python, FastAPI, Uvicorn, SQLite, JavaScript, HTML5, CSS3, Requests, PyMuPDF, python-docx, GitHub REST API.

## Implementation Methodology
1. Capture student profile and normalize skills.
2. Parse supported resume formats and extract skill keywords.
3. Fetch public GitHub metadata and infer limited language signals.
4. Calculate weighted skill coverage against six curated role profiles.
5. Convert missing skills into a role-specific action roadmap.
6. Provide question prompts and heuristic interview feedback.
7. Simulate changes in skill coverage when additional skills are selected.

## AI/ML Model Details
The submitted prototype uses a deterministic weighted skill-matching engine, keyword extraction and rule-based feedback. It does not currently contain a trained predictive ML model. This is an intentional scope decision to avoid claiming unvalidated model performance. A future research extension could evaluate semantic skill extraction and a student-outcome model on consented, representative, properly labelled data.

## Dataset Information
Role-to-skill mappings are curated in `app/main.py` for the prototype and are not represented as a validated labour-market dataset. GitHub data is retrieved live from the GitHub REST API. Resume text comes from user-uploaded files. No student outcome dataset is included. Future work should incorporate O*NET/ESCO occupation-skill taxonomies with attribution and a consented local student dataset.

## API Integrations
GitHub REST API: public user profile and repository endpoints. The application runs its own FastAPI endpoints for profile, resume, career recommendations, roadmap, interview and scenario simulation.

## Screenshots of the Application
Insert screenshots after running the application: (1) Overview dashboard, (2) Career Explorer, (3) Evidence Lab with a successful public GitHub lookup, (4) generated roadmap, (5) Interview Studio feedback, (6) Career Twin simulation.

## Challenges Faced
The main design challenge is avoiding false certainty in career guidance. Resume keywords and repository metadata are incomplete evidence. The interface therefore labels these as signals, makes the scoring method inspectable and avoids presenting scores as placement probability.

## Future Enhancements
- Add a validated semantic skill extraction pipeline.
- Map roles to maintained O*NET/ESCO occupation and skill identifiers.
- Add a trained, evaluated model only after collecting representative consented data.
- Add authenticated multi-user accounts, access controls and data deletion/export.
- Add source citations to learning recommendations and a curated course catalogue.
- Add accessibility, multilingual support and bias evaluation.
- Add a secure cloud deployment with monitoring, rate limiting and privacy controls.
