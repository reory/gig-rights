# 🤝 Contributing to Gig-Rights

Contributions, bug reports and suggestions are welcome!

Gig-Rights is a Python-based UK statutory holiday calculation and audit engine, focused on accuracy, maintainability and transparent business logic.

---

## 🛠️ Development Setup

Clone the repository:

```bash
git clone https://github.com/reory/gig-rights.git
cd gig-rights
```

Install dependencies using Python 3.14 and uv:

```bash
uv sync --group dev
```

---

## 🧪 Quality Checks

Before submitting changes, run:

```bash
make check
```

Or test individually:

```bash
make test
make lint
```

Docker tests are also available:

```bash
make test-docker
```

---

## 📋 Contribution Guidelines

- Follow PEP 8 and use Python type hints.
- Keep calculation logic deterministic and testable.
- Use `Decimal` for financial calculations.
- Preserve append-only audit integrity.
- Include tests for new features and bug fixes.
- Update documentation when behaviour changes.
- Validate statutory rule changes against authoritative UK guidance.
- Do not introduce AI or machine learning dependencies.

---

## 🚀 Pull Requests

1. Create a descriptive feature or fix branch.
2. Make focused changes with appropriate tests.
3. Run the quality checks.
4. Submit a pull request explaining your changes.

---

## 📜 Licence

By contributing, you agree that your contributions will be distributed under the project's MIT Licence.

Thanks for helping improve Gig-Rights! 😊