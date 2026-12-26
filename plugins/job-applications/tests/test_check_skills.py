"""Tests for check_skills.py: skills of a tailored CV against an invented master profile."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import check_skills  # noqa: E402

PROFILE = """# Perfil maestro

## Habilidades

- Java (1.º de DAM)
- SQL (MySQL)
- C#
- Git, uso diario
- Linux: básico
- Inglés: B2

## Proyectos

- Biblioteca Ficticia: 40 pruebas con JUnit. Pendiente de aprender: Kubernetes.
"""


def cv(*skills):
    return "# Ana\n## Competencias técnicas\n" + "\n".join(f"- {s}" for s in skills) + "\n## Proyectos\n- Docker\n"


@pytest.mark.parametrize("line", [
    "Java", "java, sql y git", "SQL (MySQL)", "**Linux** (básico)", "Linux basics", "Inglés B2",
    "**Java:** 1.º de DAM", "C# · Git | Linux.",
])
def test_skills_in_the_profile_pass(line):
    assert check_skills.compare(PROFILE, cv(line)) == []


@pytest.mark.parametrize("line, missing", [
    ("Docker", "Docker"),
    ("**Docker:** básico", "Docker"),        # the skill is often the label of its line
    ("Java, Spring Boot", "Spring, Boot"),
    ("JavaScript", "JavaScript"),            # "Java" in the profile does not cover it
    ("C", "C"),                              # nor does "C#"
    ("SQL Server", "Server"),
    ("Linux avanzado", "avanzado"),          # the profile says basic
])
def test_what_the_profile_never_says_is_missing(line, missing):
    assert check_skills.compare(PROFILE, cv(line)) == [f"MISSING  {missing}  <- - {line}"]


def test_a_name_from_outside_the_skills_section_comes_with_its_line():
    """A project backs JUnit; nothing backs Kubernetes: somebody has to read the line."""
    warnings = check_skills.compare(PROFILE, cv("JUnit", "Kubernetes"))
    assert [w.split()[:2] for w in warnings] == [["CHECK", "JUnit"], ["CHECK", "Kubernetes"]]
    assert "Pendiente de aprender" in warnings[1]


def run(monkeypatch, tmp_path, profile, tailored):
    (tmp_path / "p.md").write_text(profile, encoding="utf-8")
    (tmp_path / "cv.md").write_text(tailored, encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["check_skills.py", str(tmp_path / "p.md"), str(tmp_path / "cv.md")])
    return check_skills.main()


def test_exit_codes(monkeypatch, tmp_path, capsys):
    assert run(monkeypatch, tmp_path, PROFILE, cv("Java")) == 0
    assert run(monkeypatch, tmp_path, PROFILE, cv("Docker")) == 1
    assert "Docker" in capsys.readouterr().out


def test_a_file_without_skills_section_is_an_error_not_a_pass(monkeypatch, tmp_path, capsys):
    assert run(monkeypatch, tmp_path, "# Perfil\nJava", cv("Java")) == 2
    assert run(monkeypatch, tmp_path, PROFILE, "# Ana\n## Proyectos\n- Docker") == 2
    assert "skills section" in capsys.readouterr().err
