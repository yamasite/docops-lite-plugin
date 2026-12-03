#!/usr/bin/env python3
"""Build the curated first manual-grade benchmark manifest."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent


def evidence(
    source: str, needle: str, claim: str, *slots: str
) -> dict[str, Any]:
    return {
        "source": source.replace("/", "__"),
        "needle": needle,
        "claim": claim,
        "slots": list(slots),
    }


def project(
    *,
    id: str,
    name: str,
    category: str,
    repo: str,
    commit: str,
    license: str,
    docs: list[str],
    licenses: list[str],
    procedural_count: int,
    nonlicense_bytes: int,
    supported: list[dict[str, Any]],
    missing: list[str],
) -> dict[str, Any]:
    sources = [
        {
            "path": path,
            "snapshot": path.replace("/", "__"),
            "role": "manual_chapter",
        }
        for path in docs
    ]
    sources.extend(
        {
            "path": path,
            "snapshot": path.replace("/", "__"),
            "role": "license",
        }
        for path in licenses
    )
    return {
        "id": id,
        "name": name,
        "category": category,
        "repo": repo,
        "commit": commit,
        "license": license,
        "expected_outcome": "evidence_blocked",
        "manual_profile": {
            "chapter_count": len(docs),
            "procedural_count": procedural_count,
            "nonlicense_bytes": nonlicense_bytes,
            "readme_operational_claims": 0,
            "connected_chapters": True,
        },
        "sources": sources,
        "supported": supported,
        "missing": missing,
        "next_action": (
            "Add pinned manual passages that explicitly resolve the listed "
            "evidence gaps, then rerun the same workflow."
        ),
    }


PROJECTS = [
    project(
        id="rust-book",
        name="The Rust Programming Language",
        category="language-manual",
        repo="rust-lang/book",
        commit="1500248d8f230566e4ec9f27fcbb8fe9e2898ab1",
        license="Apache-2.0 OR MIT",
        docs=[
            "src/ch01-00-getting-started.md",
            "src/ch01-01-installation.md",
            "src/ch01-02-hello-world.md",
            "src/ch01-03-hello-cargo.md",
        ],
        licenses=["LICENSE-APACHE", "LICENSE-MIT"],
        procedural_count=3,
        nonlicense_bytes=25678,
        supported=[
            evidence(
                "src/ch01-00-getting-started.md",
                "Writing a program that prints `Hello, world!`",
                "The chapter defines a first program that prints Hello, world.",
                "task",
            ),
            evidence(
                "src/ch01-01-installation.md",
                "The following steps install the latest stable version",
                "The installation procedure targets the latest stable Rust compiler.",
                "prerequisites",
                "steps",
            ),
            evidence(
                "src/ch01-02-hello-world.md",
                "$ mkdir hello_world",
                "The procedure creates a hello_world project directory.",
                "inputs",
                "steps",
                "side_effects",
            ),
            evidence(
                "src/ch01-02-hello-world.md",
                "$ rustc main.rs",
                "The source file is compiled with rustc before running the binary.",
                "steps",
            ),
            evidence(
                "src/ch01-02-hello-world.md",
                "$ ./main",
                "The compiled program is run as a local executable.",
                "steps",
            ),
            evidence(
                "src/ch01-02-hello-world.md",
                "If `Hello, world!` did print, congratulations!",
                "Printing Hello, world is the observable success signal.",
                "success",
            ),
            evidence(
                "src/ch01-02-hello-world.md",
                "refer back to the",
                "The manual directs a reader without expected output to installation troubleshooting.",
                "recovery",
            ),
        ],
        missing=[
            "Idempotency: the selected chapters do not state whether recreating the same directory and source is safe.",
            "Retry: no bounded retry rule is defined for installation, compilation, or execution.",
            "Termination: the chapters show successful output but do not define an explicit workflow stopping rule.",
        ],
    ),
    project(
        id="django-docs",
        name="Django Documentation",
        category="web-framework-manual",
        repo="django/django",
        commit="a013c821ea7838a953869615b0bdcfdb298cc09f",
        license="BSD-3-Clause",
        docs=[
            "docs/intro/install.txt",
            "docs/intro/tutorial01.txt",
            "docs/intro/tutorial02.txt",
            "docs/faq/install.txt",
        ],
        licenses=["LICENSE"],
        procedural_count=3,
        nonlicense_bytes=41068,
        supported=[
            evidence(
                "docs/intro/tutorial01.txt",
                "Writing your first Django app, part 1",
                "The manual task is to create a first Django application.",
                "task",
            ),
            evidence(
                "docs/intro/install.txt",
                "Django requires Python",
                "Python is a prerequisite for Django.",
                "prerequisites",
            ),
            evidence(
                "docs/intro/tutorial01.txt",
                "$ django-admin startproject mysite djangotutorial",
                "The project name and destination directory are concrete inputs to startproject.",
                "inputs",
                "steps",
                "side_effects",
            ),
            evidence(
                "docs/intro/tutorial01.txt",
                "$ python manage.py runserver",
                "The generated project is started with manage.py runserver.",
                "steps",
            ),
            evidence(
                "docs/intro/tutorial01.txt",
                "You'll see a \"Congratulations!\" page",
                "The browser Congratulations page is the observable success signal.",
                "success",
            ),
            evidence(
                "docs/intro/tutorial01.txt",
                "some actions like adding files don't trigger a restart",
                "When adding files does not trigger reload, the server must be restarted.",
                "recovery",
            ),
        ],
        missing=[
            "Idempotency: startproject and database migration repetition are not given a safe-repeat contract in the selected chapters.",
            "Retry: the manual gives no retry count or backoff boundary for the first-run sequence.",
            "Termination: the selected chapters do not state an explicit command or condition for ending the development server.",
        ],
    ),
    project(
        id="flask-docs",
        name="Flask Documentation",
        category="web-framework-manual",
        repo="pallets/flask",
        commit="d73fa1cdcbd8b1465c151db8924ba58b1dd14e35",
        license="BSD-3-Clause",
        docs=[
            "docs/installation.rst",
            "docs/quickstart.rst",
            "docs/tutorial/index.rst",
            "docs/tutorial/install.rst",
        ],
        licenses=["LICENSE.txt"],
        procedural_count=3,
        nonlicense_bytes=38722,
        supported=[
            evidence(
                "docs/quickstart.rst",
                "Eager to get started? This page gives a good introduction",
                "The quickstart defines the first Flask application task.",
                "task",
            ),
            evidence(
                "docs/quickstart.rst",
                "Follow :doc:`installation` to set up a project and install Flask first.",
                "Flask installation is a prerequisite to the quickstart.",
                "prerequisites",
            ),
            evidence(
                "docs/installation.rst",
                "$ python3 -m venv .venv",
                "The procedure creates a project-local virtual environment.",
                "steps",
                "side_effects",
            ),
            evidence(
                "docs/quickstart.rst",
                "$ flask --app hello run",
                "The hello application module is the input to the run command.",
                "inputs",
                "steps",
            ),
            evidence(
                "docs/quickstart.rst",
                "* Running on http://127.0.0.1:5000 (Press CTRL+C to quit)",
                "The local URL is the success signal and Ctrl+C terminates the server.",
                "success",
                "termination",
            ),
            evidence(
                "docs/quickstart.rst",
                "If another program is already using port 5000",
                "The manual identifies the address-in-use failure case.",
                "recovery",
            ),
            evidence(
                "docs/tutorial/install.rst",
                "you'll only need to re-install if you change the metadata",
                "Editable installation only needs repetition after metadata changes.",
                "idempotency",
            ),
        ],
        missing=[
            "Retry: the selected chapters identify a port conflict but do not define a bounded retry rule after recovery.",
        ],
    ),
    project(
        id="fastapi-docs",
        name="FastAPI Documentation",
        category="web-framework-manual",
        repo="fastapi/fastapi",
        commit="50113da16fec53b66b80d75e80a89296de4fa5a5",
        license="MIT",
        docs=[
            "docs/en/docs/index.md",
            "docs/en/docs/virtual-environments.md",
            "docs/en/docs/tutorial/first-steps.md",
            "docs/en/docs/deployment/manually.md",
        ],
        licenses=["LICENSE"],
        procedural_count=4,
        nonlicense_bytes=47084,
        supported=[
            evidence(
                "docs/en/docs/index.md",
                "web framework for building APIs with Python",
                "The task is to build and run a Python API.",
                "task",
            ),
            evidence(
                "docs/en/docs/virtual-environments.md",
                "you should use a **virtual environment**",
                "A virtual environment is the documented package-isolation prerequisite.",
                "prerequisites",
            ),
            evidence(
                "docs/en/docs/index.md",
                "Create a file `main.py` with:",
                "The application input is a main.py file containing the documented app.",
                "inputs",
                "steps",
                "side_effects",
            ),
            evidence(
                "docs/en/docs/index.md",
                "$ uv run fastapi dev",
                "The development server is started through uv.",
                "steps",
            ),
            evidence(
                "docs/en/docs/tutorial/first-steps.md",
                "It will show a JSON starting with something like:",
                "The root endpoint returns a documented JSON response as success.",
                "success",
            ),
            evidence(
                "docs/en/docs/tutorial/first-steps.md",
                "Press CTRL+C to quit",
                "Ctrl+C terminates the development server.",
                "termination",
            ),
        ],
        missing=[
            "Recovery: the selected chapters do not provide a first-run failure diagnosis and corrective action.",
            "Idempotency: safe repetition of project creation and dependency installation is not specified.",
            "Retry: no retry trigger, count, or backoff boundary is defined.",
        ],
    ),
    project(
        id="vue-docs",
        name="Vue Documentation",
        category="frontend-framework-manual",
        repo="vuejs/docs",
        commit="40aa88af0094f7bab4aaf786e55c748a6a251d88",
        license="MIT",
        docs=[
            "src/guide/introduction.md",
            "src/guide/quick-start.md",
            "src/guide/essentials/application.md",
            "src/guide/best-practices/production-deployment.md",
        ],
        licenses=["LICENSE"],
        procedural_count=3,
        nonlicense_bytes=35126,
        supported=[
            evidence(
                "src/guide/quick-start.md",
                "scaffold a Vue [Single Page Application]",
                "The task is to scaffold a local Vue single-page application.",
                "task",
            ),
            evidence(
                "src/guide/quick-start.md",
                "Install [Node.js](https://nodejs.org/) version",
                "The manual pins an accepted Node.js version range.",
                "prerequisites",
            ),
            evidence(
                "src/guide/quick-start.md",
                "You will be presented with prompts for several optional features",
                "Scaffolding requires explicit feature-selection inputs.",
                "inputs",
            ),
            evidence(
                "src/guide/quick-start.md",
                "$ npm create vue@latest",
                "The npm scaffold command creates the project.",
                "steps",
                "side_effects",
            ),
            evidence(
                "src/guide/quick-start.md",
                "$ npm run dev",
                "The generated project is started with the documented development command.",
                "steps",
            ),
            evidence(
                "src/guide/quick-start.md",
                "production-ready build of your app in the project's `./dist` directory",
                "A production build creates observable output in the dist directory.",
                "success",
                "side_effects",
            ),
        ],
        missing=[
            "Recovery: the selected chapters do not give a corrective action for a failed scaffold or first development start.",
            "Idempotency: repeating scaffold, install, or build in the same project is not characterized.",
            "Retry: no bounded retry policy is documented.",
            "Termination: the selected chapters do not state how to stop the development server.",
        ],
    ),
    project(
        id="vite-docs",
        name="Vite Documentation",
        category="frontend-tooling-manual",
        repo="vitejs/vite",
        commit="5f894339d27882fedc86bf6b1076fa6d92e404f3",
        license="MIT",
        docs=[
            "docs/guide/index.md",
            "docs/guide/cli.md",
            "docs/guide/build.md",
            "docs/guide/troubleshooting.md",
        ],
        licenses=["LICENSE"],
        procedural_count=4,
        nonlicense_bytes=57750,
        supported=[
            evidence(
                "docs/guide/index.md",
                "create-vite is a tool to quickly start a project",
                "The task is to create and start a project from a Vite template.",
                "task",
            ),
            evidence(
                "docs/guide/index.md",
                "Vite requires [Node.js]",
                "The manual pins supported Node.js versions.",
                "prerequisites",
            ),
            evidence(
                "docs/guide/index.md",
                "$ npm create vite@latest my-vue-app -- --template vue",
                "The project name and Vue template are concrete scaffold inputs.",
                "inputs",
                "steps",
                "side_effects",
            ),
            evidence(
                "docs/guide/index.md",
                "npm run dev",
                "The generated project is started through its npm dev script.",
                "steps",
            ),
            evidence(
                "docs/guide/build.md",
                "produces an application bundle that is suitable to be served",
                "A successful production build produces a serveable application bundle.",
                "success",
                "side_effects",
            ),
            evidence(
                "docs/guide/cli.md",
                "Exit if specified port is already in use",
                "Strict-port mode turns a port conflict into an explicit failure.",
                "recovery",
            ),
        ],
        missing=[
            "Idempotency: the manual does not state the safe-repeat behavior of scaffolding into the same path.",
            "Retry: troubleshooting actions have no bounded retry rule for the fixed first-success path.",
            "Termination: the selected chapters do not state how to stop the development server.",
        ],
    ),
    project(
        id="kubernetes-docs",
        name="Kubernetes Documentation",
        category="operations-manual",
        repo="kubernetes/website",
        commit="a199ec8be7360da84d69687e9c16710f462194a2",
        license="CC-BY-4.0",
        docs=[
            "content/en/docs/tasks/tools/install-kubectl-linux.md",
            "content/en/docs/tutorials/hello-minikube.md",
            "content/en/docs/tutorials/kubernetes-basics/create-cluster/cluster-intro.md",
            "content/en/docs/tutorials/kubernetes-basics/deploy-app/deploy-intro.md",
            "content/en/docs/tutorials/kubernetes-basics/explore/explore-intro.md",
        ],
        licenses=["LICENSE"],
        procedural_count=5,
        nonlicense_bytes=45728,
        supported=[
            evidence(
                "content/en/docs/tutorials/hello-minikube.md",
                "run a sample app on Kubernetes using minikube",
                "The tutorial task is to run a sample application on local minikube.",
                "task",
            ),
            evidence(
                "content/en/docs/tutorials/hello-minikube.md",
                "assumes that you have already set up `minikube`",
                "A configured minikube installation is required.",
                "prerequisites",
            ),
            evidence(
                "content/en/docs/tutorials/hello-minikube.md",
                "kubectl create deployment hello-node --image=",
                "The deployment name, image, and HTTP port are explicit inputs.",
                "inputs",
                "steps",
                "side_effects",
            ),
            evidence(
                "content/en/docs/tutorials/hello-minikube.md",
                "minikube start",
                "The procedure starts the local cluster.",
                "steps",
            ),
            evidence(
                "content/en/docs/tutorials/hello-minikube.md",
                "The output from the above command should show all components Running or Configured",
                "Running or Configured components are the cluster success signal.",
                "success",
            ),
            evidence(
                "content/en/docs/tutorials/kubernetes-basics/explore/explore-intro.md",
                "please wait a couple of seconds and list the Pods again",
                "When no Pods are running, the manual permits one delayed list retry.",
                "recovery",
                "retry",
            ),
            evidence(
                "content/en/docs/tutorials/hello-minikube.md",
                "kubectl delete deployment hello-node",
                "Cleanup deletes the created deployment.",
                "side_effects",
                "termination",
            ),
            evidence(
                "content/en/docs/tutorials/hello-minikube.md",
                "minikube delete",
                "Final cleanup deletes the local minikube cluster.",
                "side_effects",
                "termination",
            ),
        ],
        missing=[
            "Idempotency: the manual does not state that repeating cluster and deployment creation with the same names is safe.",
        ],
    ),
    project(
        id="helm-docs",
        name="Helm Documentation",
        category="operations-manual",
        repo="helm/helm-www",
        commit="34f4ff8cb523427bb8545b45d7bd2ed1bb46cf56",
        license="Apache-2.0",
        docs=[
            "docs/intro/install.mdx",
            "docs/intro/quickstart.md",
            "docs/intro/using_helm.mdx",
            "docs/helm/helm_uninstall.md",
        ],
        licenses=["LICENSE"],
        procedural_count=4,
        nonlicense_bytes=38408,
        supported=[
            evidence(
                "docs/intro/quickstart.md",
                "quickly get started using Helm",
                "The task is to install a chart and verify a first Helm release.",
                "task",
            ),
            evidence(
                "docs/intro/quickstart.md",
                "You must have Kubernetes installed",
                "Access to Kubernetes is a prerequisite.",
                "prerequisites",
            ),
            evidence(
                "docs/intro/quickstart.md",
                "$ helm install my-podinfo oci://",
                "Release name, OCI chart, and version are explicit install inputs.",
                "inputs",
                "steps",
                "side_effects",
            ),
            evidence(
                "docs/intro/quickstart.md",
                "$ curl http://localhost:9898",
                "A request to the forwarded local endpoint verifies the release.",
                "success",
            ),
            evidence(
                "docs/intro/using_helm.mdx",
                "$ helm rollback happy-panda 1",
                "The manual provides rollback as a recovery action.",
                "recovery",
            ),
            evidence(
                "docs/intro/quickstart.md",
                "$ helm uninstall my-podinfo",
                "The quickstart removes the created release.",
                "side_effects",
                "termination",
            ),
            evidence(
                "docs/helm/helm_uninstall.md",
                "--ignore-not-found",
                "Uninstall can treat an absent release as success.",
                "idempotency",
            ),
        ],
        missing=[
            "Retry: the selected chapters do not define when or how many times the fixed installation and verification sequence may be retried.",
        ],
    ),
    project(
        id="prometheus-docs",
        name="Prometheus Documentation",
        category="observability-manual",
        repo="prometheus/docs",
        commit="3713ac2990dbecb30392623b9ff083c77ca45d4d",
        license="Apache-2.0",
        docs=[
            "docs/introduction/overview.md",
            "docs/introduction/first_steps.md",
            "docs/tutorials/getting_started.md",
            "docs/guides/node-exporter.md",
        ],
        licenses=["LICENSE"],
        procedural_count=3,
        nonlicense_bytes=23046,
        supported=[
            evidence(
                "docs/introduction/first_steps.md",
                "show you how to install, configure and monitor",
                "The task is to install and configure Prometheus to monitor itself.",
                "task",
            ),
            evidence(
                "docs/guides/node-exporter.md",
                "download the latest release",
                "The manual requires a platform release archive.",
                "prerequisites",
            ),
            evidence(
                "docs/introduction/first_steps.md",
                "file called `prometheus.yml`",
                "The local YAML configuration file is an explicit input.",
                "inputs",
            ),
            evidence(
                "docs/introduction/first_steps.md",
                "./prometheus --config.file=prometheus.yml",
                "Prometheus starts with the selected configuration file.",
                "steps",
            ),
            evidence(
                "docs/introduction/first_steps.md",
                "browse to a status page about itself at http://localhost:9090",
                "The local status page is the observable success signal.",
                "success",
            ),
            evidence(
                "docs/guides/node-exporter.md",
                "Success! The Node Exporter is now exposing metrics",
                "The metrics endpoint output provides an additional success signal.",
                "success",
            ),
        ],
        missing=[
            "Recovery: no failure-and-correction branch is given for the fixed Prometheus first-run path.",
            "Side effects: the selected chapters do not bound local storage or process state created by the run.",
            "Idempotency: repeated setup and startup behavior is not specified.",
            "Retry: no bounded retry policy is documented.",
            "Termination: the selected chapters do not state how to stop the server processes.",
        ],
    ),
    project(
        id="godot-docs",
        name="Godot Documentation",
        category="game-engine-manual",
        repo="godotengine/godot-docs",
        commit="2fefa1c770e8b8d10eb7ae51f7ed31534a1ff660",
        license="CC-BY-3.0",
        docs=[
            "getting_started/first_2d_game/index.rst",
            "getting_started/first_2d_game/01.project_setup.rst",
            "getting_started/first_2d_game/02.player_scene.rst",
            "getting_started/first_2d_game/03.coding_the_player.rst",
            "getting_started/first_2d_game/07.finishing-up.rst",
        ],
        licenses=["LICENSE.txt"],
        procedural_count=4,
        nonlicense_bytes=31290,
        supported=[
            evidence(
                "getting_started/first_2d_game/index.rst",
                "create your first complete 2D",
                "The tutorial task is to create a complete first 2D game.",
                "task",
            ),
            evidence(
                "getting_started/first_2d_game/index.rst",
                "you have some programming experience already",
                "Prior programming experience is a stated prerequisite.",
                "prerequisites",
            ),
            evidence(
                "getting_started/first_2d_game/index.rst",
                "dodge_the_creeps_2d_assets.zip",
                "The named project starter archive is a required input.",
                "inputs",
            ),
            evidence(
                "getting_started/first_2d_game/01.project_setup.rst",
                "Launch Godot and create a new project.",
                "The procedure creates a new local Godot project.",
                "steps",
                "side_effects",
            ),
            evidence(
                "getting_started/first_2d_game/03.coding_the_player.rst",
                "Click \"Run Current Scene\"",
                "Running the current scene is the documented validation action.",
                "steps",
                "success",
            ),
            evidence(
                "getting_started/first_2d_game/03.coding_the_player.rst",
                "If you get an error in the \"Debugger\" panel",
                "The tutorial identifies a debugger error branch.",
                "recovery",
            ),
            evidence(
                "getting_started/first_2d_game/07.finishing-up.rst",
                "Now when the start button appears",
                "The finished interaction starts from the visible Start button or Enter key.",
                "success",
            ),
        ],
        missing=[
            "Idempotency: repeated project, scene, node, and input-action creation is not characterized.",
            "Retry: the selected chapters do not define bounded retries after editor validation failures.",
            "Termination: completion of the tutorial is described, but no explicit stop or cleanup condition is defined.",
        ],
    ),
    project(
        id="postgresql-manual",
        name="PostgreSQL Manual",
        category="database-manual",
        repo="postgres/postgres",
        commit="3ee0edb9169ff7b46bc858062007bb97c7cc1ae7",
        license="PostgreSQL",
        docs=[
            "doc/src/sgml/installation.sgml",
            "doc/src/sgml/runtime.sgml",
            "doc/src/sgml/start.sgml",
            "doc/src/sgml/query.sgml",
        ],
        licenses=["COPYRIGHT"],
        procedural_count=4,
        nonlicense_bytes=324084,
        supported=[
            evidence(
                "doc/src/sgml/start.sgml",
                "<title>Getting Started</title>",
                "The manual task is to initialize, start, and query PostgreSQL.",
                "task",
            ),
            evidence(
                "doc/src/sgml/installation.sgml",
                "software packages are required for building",
                "The source installation chapter enumerates build prerequisites.",
                "prerequisites",
            ),
            evidence(
                "doc/src/sgml/runtime.sgml",
                "specify the desired",
                "The database data directory is an explicit initdb input.",
                "inputs",
            ),
            evidence(
                "doc/src/sgml/runtime.sgml",
                "pg_ctl start -l logfile",
                "The server is started through pg_ctl with a log file.",
                "steps",
                "side_effects",
            ),
            evidence(
                "doc/src/sgml/start.sgml",
                "<userinput>createdb mydb</userinput>",
                "The tutorial creates a database before connecting to it.",
                "steps",
                "side_effects",
            ),
            evidence(
                "doc/src/sgml/query.sgml",
                "The output should be:",
                "The query tutorial provides expected output for validation.",
                "success",
            ),
            evidence(
                "doc/src/sgml/start.sgml",
                "connection to server on socket",
                "The manual provides diagnostic branches for failed local connections.",
                "recovery",
            ),
            evidence(
                "doc/src/sgml/runtime.sgml",
                "will refuse to run if the data directory",
                "initdb refuses a non-empty existing data directory.",
                "idempotency",
            ),
            evidence(
                "doc/src/sgml/runtime.sgml",
                "for starting and stopping the",
                "pg_ctl is the documented server start and stop mechanism.",
                "termination",
            ),
        ],
        missing=[
            "Retry: the selected chapters diagnose failures but do not define a bounded retry policy for initialization, startup, or connection.",
        ],
    ),
    project(
        id="transformers-docs",
        name="Transformers Documentation",
        category="machine-learning-manual",
        repo="huggingface/transformers",
        commit="c320b44962f99e47440cd07e3ed42a3d85023b2a",
        license="Apache-2.0",
        docs=[
            "docs/source/en/installation.md",
            "docs/source/en/quicktour.md",
            "docs/source/en/pipeline_tutorial.md",
            "docs/source/en/run_scripts.md",
        ],
        licenses=["LICENSE"],
        procedural_count=4,
        nonlicense_bytes=46146,
        supported=[
            evidence(
                "docs/source/en/quicktour.md",
                "run inference with [`Pipeline`]",
                "The first-success task is to run inference through Pipeline.",
                "task",
            ),
            evidence(
                "docs/source/en/installation.md",
                "tested on Python 3.10+ and PyTorch 2.5+",
                "The manual states tested Python and PyTorch prerequisites.",
                "prerequisites",
            ),
            evidence(
                "docs/source/en/installation.md",
                "pipeline('sentiment-analysis')('hugging face is the best')",
                "Task and text are concrete inference inputs.",
                "inputs",
                "steps",
            ),
            evidence(
                "docs/source/en/installation.md",
                'uv pip install "transformers[torch]"',
                "The documented command installs Transformers with PyTorch.",
                "steps",
                "side_effects",
            ),
            evidence(
                "docs/source/en/installation.md",
                "{'label': 'POSITIVE', 'score':",
                "A positive label and score are the observable smoke-test output.",
                "success",
            ),
            evidence(
                "docs/source/en/installation.md",
                "model is downloaded from the Hub and locally cached",
                "Loading a pretrained model creates a local cache.",
                "side_effects",
            ),
            evidence(
                "docs/source/en/installation.md",
                "does not re-check the Hub for each one",
                "A pinned commit uses cached files without repeated Hub checks.",
                "idempotency",
            ),
            evidence(
                "docs/source/en/run_scripts.md",
                "resumes training from a specific checkpoint folder",
                "Training can recover from interruption using a specific checkpoint.",
                "recovery",
                "retry",
            ),
        ],
        missing=[
            "Termination: the inference smoke test has expected output, but the selected chapters do not state an explicit workflow stopping condition.",
        ],
    ),
]


def main() -> None:
    manifest = {
        "schema_version": "docops/open-source-benchmark/v1",
        "benchmark_id": "MANUAL-20260924-001",
        "track": "manual",
        "task": (
            "Create a one-page dual-audience local first-success quickstart "
            "using only pinned official manual chapters."
        ),
        "publish_target": "public",
        "evidence_gate": True,
        "findings": [
            "This track admits multi-chapter official manuals, not repository landing pages.",
            "README files cannot support operational evidence slots.",
            "Manual eligibility and ten-slot evidence completeness are separate gates.",
            "Product execution and blind human review remain not_run.",
        ],
        "projects": PROJECTS,
    }
    destination = HERE / "round-1" / "manifest.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(destination)


if __name__ == "__main__":
    main()
