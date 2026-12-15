# SPDX-FileCopyrightText: 2012 Hynek Schlawack <hs@ox.cx>
#
# SPDX-License-Identifier: MIT

from __future__ import annotations

import shutil
import tomllib

from pathlib import Path

import nox
import nox_uv


nox.options.sessions = ["ruff", "pre_commit", "tests", "docs", "mypy"]
nox.options.reuse_existing_virtualenvs = True
nox.options.error_on_external_run = True

# First version with parallel support.
nox.needs_version = ">=2026.08.10"
nox.options.default_venv_backend = "uv"


pyp = tomllib.loads(Path("pyproject.toml").read_text())
ALL_SUPPORTED = [
    pv.rsplit(" ")[-1]
    for pv in pyp["project"]["classifiers"]
    if pv.startswith("Programming Language :: Python :: ")
]


def _install_pkg(session: nox.Session) -> None:
    """
    Install doc2dash on top of the locked dependencies installed by nox-uv.

    Always reinstall it, so reused virtualenvs never test a stale build.
    """
    session.install("--no-deps", "--reinstall-package=doc2dash", ".")


@nox_uv.session(tags=["lint"], allow_parallel=True, uv_only_groups=["lint"])
def ruff(session: nox.Session) -> None:
    session.run("ruff", "check", "--fix", "--exit-non-zero-on-fix", ".")
    session.run("ruff", "format", "--exit-non-zero-on-format", ".")


@nox_uv.session(tags=["lint"], allow_parallel=True, uv_only_groups=["lint"])
def pre_commit(session: nox.Session) -> None:
    session.run("prek", "run", "--all-files")


@nox_uv.session(
    python=["pypy3.11", *ALL_SUPPORTED],
    allow_parallel=True,
    uv_groups=["cov"],
    uv_no_install_project=True,
)
def tests(session: nox.Session) -> None:
    _install_pkg(session)

    # Ensure that rich doesn't add format sequences.
    env = {"TERM": "dumb"}

    session.run("coverage", "run", "-m", "pytest", *session.posargs, env=env)
    session.run("coverage", "run", "-m", "doc2dash", "--version")


@nox_uv.session(requires=["tests"], uv_only_groups=["cov"])
def coverage_report(session: nox.Session) -> None:
    session.run("coverage", "combine")
    session.run("coverage", "report")


@nox_uv.session(
    allow_parallel=True,
    uv_groups=["typing", "nox"],
    uv_no_install_project=True,
)
def mypy(session: nox.Session) -> None:
    session.run("mypy", "src", "noxfile.py")


@nox_uv.session(uv_only_groups=["sample-docs"])
def rebuild_sample_docs(session: nox.Session) -> None:
    session.chdir(
        Path("tests") / "parsers" / "intersphinx" / "example-sphinx-docs"
    )

    # Awkward name to avoid "_build" / "build" from .gitignore.
    session.run("sphinx-build", "-M", "html", "source", "built_docs")

    # Clean up stuff we don't need.
    built = Path("built_docs")
    html = built / "html"

    shutil.rmtree(built / "doctrees")
    shutil.rmtree(html / "_sources")
    shutil.rmtree(html / "_static")
    (html / ".buildinfo").unlink()
    (html / "searchindex.js").unlink()


# The macros plugin imports doc2dash, so the project must be installed.
@nox_uv.session(allow_parallel=True, uv_groups=["docs"])
def docs(session: nox.Session) -> None:
    if session.posargs:
        session.run("zensical", *session.posargs)
    else:
        session.run("zensical", "build", "--clean", "--strict")
