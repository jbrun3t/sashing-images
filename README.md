# sashing-images

The container images [sashing-ci](https://github.com/jbrun3t/sashing-ci) runs
on. They hold the runtimes only: the pipeline, its tasks and the project
settings are mounted.

| Image | Contents | Mounts |
| --- | --- | --- |
| `sashing-master` | Buildbot master | `/opt/sashing`: sashing-ci's `master/`; `/etc/sashing-ci`: project settings; `/buildbot`: persistent state |
| `sashing-worker` | Buildbot worker, kernel toolchains, tuxmake, b4, dtschema | `/opt/sashing/tasks`: sashing-ci's `tasks/`; `/home/sashing`: persistent trees and caches |
| `sashing-web` | Read-only dashboard for the master's API | `/etc/sashing-ci`: project settings |

The master needs `WORKERPASS`; a worker needs `WORKERNAME`, `WORKERPASS` and
`BUILDMASTER`. The dashboard listens on port `8011` and reaches the master's
API at `localhost:8010` unless `SASHING_API` names another, so by default it runs in
the master's pod.

## What the pipeline can rely on

Versions are the `ARG`s at the top of each Containerfile.

- Master: Buildbot, with `/opt/sashing` on `PYTHONPATH` for the modules
  `master.cfg` imports, and Debian's shell tools (`sh`, `awk`) for step summaries.
- Worker: `/opt/sashing/tasks` first on `PATH`. b4, dtschema and yamllint are in
  the virtualenv at `/opt/venv`, so a task importing b4 runs with
  `/opt/venv/bin/python`. tuxmake, ccache, clang and the native gcc come from
  the tuxmake base image. The system `python3` has the modules checkpatch and
  the binding checks need (ply, GitPython, ruamel.yaml), plus codespell and gpg.

## Published images

[Publish images](https://github.com/jbrun3t/sashing-images/actions/workflows/images.yml)
publishes all three for every push to `main`, tagged with the full commit SHA:

```
ghcr.io/jbrun3t/sashing-master:COMMIT_SHA
ghcr.io/jbrun3t/sashing-worker:COMMIT_SHA
ghcr.io/jbrun3t/sashing-web:COMMIT_SHA
```

## Build locally

From the repository root:

```sh
podman build -f master/Containerfile -t localhost/sashing-master .
podman build -f worker/Containerfile -t localhost/sashing-worker .
podman build -f web/Containerfile -t localhost/sashing-web .
```

For the web image, `--build-arg REVISION="$(git rev-parse HEAD)"` adds a source
link to the footer.

The worker installs the latest dtschema when it is built. If the kernel
requires a newer one, rebuild the worker image with `--no-cache` and restart
the workers after their builds finish.
