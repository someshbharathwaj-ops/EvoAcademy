# Contributing to EvoAcademy

Thank you for your interest in contributing to **EvoAcademy**! We welcome contributions from researchers, educators, machine learning engineers, and open-source software developers.

EvoAcademy is dedicated to improving the pedagogical quality, factual rigor, and literature grounding of AI mentors specialized in Evolutionary Computation.

---

## 1. Code of Conduct

We are committed to providing a welcoming, inclusive, and harassment-free environment for all contributors. Please treat fellow community members with respect, constructive feedback, and professional courtesy.

---

## 2. How to Contribute

### Reporting Bugs
1. Search existing GitHub Issues to see if the issue has already been reported.
2. If not, open a new Issue providing:
   - Clear description of the unexpected behavior.
   - Exact steps to reproduce.
   - Operating system, Python version, Node.js version, and Ollama model status.
   - Relevant error tracebacks or console logs.

### Proposing New Features or Knowledge Assets
1. Open an Issue outlining the proposed feature or knowledge domain.
2. For new literature additions (papers or textbooks), include publication details (authors, venue, year, open-access link).

---

## 3. Development Workflow

1. **Fork and Clone the Repository:**
   ```bash
   git clone https://github.com/your-username/EvoAcademy.git
   cd EvoAcademy
   ```
2. **Create a Feature Branch:**
   ```bash
   git checkout -b feat/your-feature-name
   ```
3. **Set Up Development Environments:**
   Follow the detailed setup guide in [`docs/SETUP_AND_TROUBLESHOOTING.md`](docs/SETUP_AND_TROUBLESHOOTING.md).
4. **Implement Your Changes:**
   Follow the architectural guidelines in [`docs/DEVELOPMENT_GUIDE.md`](docs/DEVELOPMENT_GUIDE.md).
   - Ensure explicit type hints are present on all Python signatures.
   - Ensure strict TypeScript typing in frontend components.
   - Preserve existing pedagogical guardrails and No Free Lunch compliance.
5. **Run the Automated Test Suites:**
   ```bash
   # Backend tests (319 tests)
   $env:PYTHONPATH='backend'; python -m pytest backend/tests/unit backend/tests/integration

   # Frontend tests (45 tests)
   npm --prefix frontend test -- --run
   ```

---

## 4. Git Commit Message Conventions

EvoAcademy strictly follows the [Conventional Commits](https://www.conventionalcommits.org/) standard. Commit messages must be structured as follows:

```text
<type>(<scope>): <short description in imperative present tense>

[optional body explaining motivation and architectural context]
```

### Allowed Types:
- `feat`: A new user-facing feature or pedagogical capability.
- `fix`: A bug fix or guardrail repair.
- `docs`: Documentation-only updates or report additions.
- `test`: Adding or updating test cases, benchmarks, or mocks.
- `refactor`: Code changes that neither fix a bug nor add a feature.
- `chore`: Maintenance tasks, `.gitignore` updates, or dependency version bumps.

### Examples:
- `feat(chat): make guided action steps individually clickable`
- `fix(guardrail): intercept unconditional superiority claims in can_i_use mode`
- `docs(api): document multi-turn history contract in ask endpoint`
- `test(pedagogy): add unit tests for multi-paragraph answer structure`

---

## 5. Pull Request Submission Checklist

Before submitting your Pull Request:
- [ ] Branch is up to date with `main`.
- [ ] All 319 backend tests pass cleanly.
- [ ] All 45 frontend tests pass cleanly.
- [ ] New features include corresponding unit or integration tests.
- [ ] No temporary files, `.env` files, or local build caches are committed.
- [ ] Documentation has been updated to reflect any API or schema changes.
