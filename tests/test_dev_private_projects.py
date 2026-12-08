"""dev finds tasks for a project kept in a private folder outside the dotfiles repo.

Run: python3 -m pytest tests
"""
import os
import pathlib
import subprocess

DEV = pathlib.Path(__file__).resolve().parent.parent / "bin" / "dev"


def a_project(tmp_path):
    project = tmp_path / "code" / "work-monorepo"
    (project / ".git").mkdir(parents=True)
    return project


def private_tasks_for(home, project, file_name="work.toml"):
    folder = home / ".config" / "dev" / "projects"
    folder.mkdir(parents=True)
    (folder / file_name).write_text(f'root = "{project}"\n\n[tasks.api]\ncmd = "./gradlew run"\n')


def listed_tasks(home, project):
    env = {**os.environ, "HOME": str(home), "XDG_CONFIG_HOME": str(home / ".config"), "NO_COLOR": "1"}
    env.pop("DEV_PROJECTS_DIR", None)
    result = subprocess.run([str(DEV), "tasks"], cwd=project, env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    return result.stdout


def test_tasks_kept_in_the_private_folder_show_up_for_their_project(tmp_path):
    home, project = tmp_path / "home", a_project(tmp_path)
    private_tasks_for(home, project)

    tasks = listed_tasks(home, project)

    assert "api" in tasks
    assert "work.toml" in tasks


def test_private_tasks_for_another_project_stay_out(tmp_path):
    home, project = tmp_path / "home", a_project(tmp_path)
    private_tasks_for(home, tmp_path / "code" / "somewhere-else")

    tasks = listed_tasks(home, project)

    assert "api" not in tasks
