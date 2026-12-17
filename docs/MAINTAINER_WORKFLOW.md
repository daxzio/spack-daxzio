# Spack package updates (davekeeshan)

Canonical maintainer workflow for packages with `maintainers("davekeeshan")`. Keep this file in sync when process changes.

## Repositories

| Repo | GitHub | Package path | Branch |
|------|--------|--------------|--------|
| **spack-daxzio** (this repo) | `daxzio/spack-daxzio` | `spack_repo/daxzio/extras/packages/` | `main` |
| **spack-packages** (builtin fork) | `daxzio/spack-packages` | `repos/spack_repo/builtin/packages/` | `develop` |
| **upstream builtin** | `spack/spack-packages` | (PR target only) | `develop` |

Typical local layout: sibling clones `spack/`, `spack-packages/`, `spack-daxzio/` under one parent directory.

Spack env:

```bash
source <path-to-spack>/share/spack/setup-env.sh
# repos: daxzio extras (this repo) + daxzio builtin (spack-packages)
```

## “Check my packages” (bulk refresh)

1. `rg 'maintainers\("davekeeshan"\)'` under both package trees above.
2. For each package, compare the newest concrete `version()` in `package.py` to the latest **stable** upstream release (git tag, GitHub release, or tarball as appropriate). Skip packages already current.
3. One bump branch and one upstream PR per outdated **spack-packages** recipe. For **spack-daxzio** extras, commit on **`main`** and push (no PR).
4. If a row in the **setup action map** matches the package, publish the `daxzio/*-package` release first, then update the setup action (pins in README, test workflow, example strings in `action.yml`), push `main`, and move the floating `v1` tag to that commit.

`setup-eda` on GitHub is legacy CI workflows only — not part of this map.

### Setup action map

| Package | Setup action | Prebuilt assets |
|---------|--------------|-----------------|
| yosys | `daxzio/setup-yosys` | `daxzio/yosys-package` |
| icarus | `daxzio/setup-icarus` | `daxzio/icarus-package` |
| xezim | `daxzio/setup-xezim` | `daxzio/xezim-package` |
| verible | `daxzio/setup-verible` | `daxzio/verible-package` |

Optional local clones: `setup-<pkg>` and `<pkg>-package` repos next to your Spack trees. Publish via Actions → **Build** on the package repo (yosys-package also has a weekly watch-upstream workflow).

## Bump patterns by package type

### spack-packages — semver git tags (yosys, …)

1. Resolve commit: `git ls-remote <url> 'refs/tags/vX.YY^{}'`
2. Add one `version()` line after `version("master", …)`, before previous latest.
3. Use `commit="…", submodules=True` when upstream needs submodules (yosys always).
4. **No inline `#` comments** on version lines.
5. Branch: `<pkg>-<version>` (e.g. `yosys-0.69`, `verilator-5.052`).
6. Commit message: `<pkg>: add v<version>` (e.g. `yosys: add v0.69`).
7. Extended commit body only when the **recipe** changes (see yosys 0.67 CMake migration).

### spack-packages — tarball releases (verilator)

1. Add `version("X.YYY", sha256="…")` — sha from `spack checksum verilator@X.YYY` or release tarball.
2. Same branch/commit pattern: `verilator-5.052`, `verilator: add v5.052`.

### spack-daxzio — date versions (openocd)

Date versions are a stopgap, used only while upstream's last release is a significant number of commits behind. Once an upstream release is at or past a date version's commit, remove that date version and use the release. Date versions sort above semver releases (`2026.x` > `1.2.0`), so a stale one silently wins over a newer release.

1. Resolve commit from upstream tag/date.
2. Add `version("YYYY.MM.DD", commit="…")` after `master`.
3. Commit on `main`: `Add YYYY.MM.DD` or `Add a newer tag, YYYY.MM.DD`.

### spack-daxzio — Icarus devel snapshot (dated master tip)

**Extras overlay only** (`spack_repo/daxzio/extras/packages/icarus/package.py` extends builtin).

1. `commit=$(git ls-remote https://github.com/steveicarus/iverilog.git refs/heads/master | awk '{print $1}')`
2. Add `version("YYYY.MM.DD", commit="…")` as the newest line in the overlay (today’s calendar date, master tip).
3. Publish matching prebuilt release on **`daxzio/icarus-package`**: Actions → **Build** with `tag=YYYY.MM.DD`, `ref=<commit>`, `version_tag=YYYY.MM.DD-dirty`, `latest=true`, `targets=all`.
4. Update **`daxzio/setup-icarus`**: README examples/tags table and `.github/workflows/test.yml` grep for `YYYY.MM.DD-dirty`; push `main` and move floating tag **`v1`**.
5. On **spack-daxzio** `main`: commit (`icarus: add YYYY.MM.DD snapshot` or `Add YYYY.MM.DD`) and `git push origin main`.

### spack-daxzio — git-commit pins (nextpnr-*, icestorm, prjxray, ghdl, …)

1. Resolve commit: `git ls-remote <url> 'refs/tags/vX.Y^{}'` or branch tip.
2. Add `version("X.Y", commit="…", submodules=True)` when needed.
3. Commit message varies; toolchain additions get descriptive bodies. Simple bumps: add version line only.
4. Packages in `.github/update-packages-exclude` need **manual** bumps (git-only, no `spack checksum --latest`).

## Verify before commit

```bash
source <path-to-spack>/share/spack/setup-env.sh
spack spec -I <pkg>@<version>
spack install <pkg>@<version>
spack load /<hash>          # use hash if multiple matches
<pkg-binary> --version      # or equivalent smoke test
```

Fix recipe failures before committing. Yosys builds ~30 min with submodules.

## Git workflow

### spack-packages (builtin, upstream PR)

1. `git fetch upstream develop && git checkout -b <pkg>-<version> upstream/develop` (`upstream` = `spack/spack-packages`; `origin` = `daxzio/spack-packages`).
2. Commit on that branch.
3. `git push -u origin HEAD`
4. Open PR **to upstream**: `gh pr create --repo spack/spack-packages --base develop --head daxzio:<branch>`
5. Do **not** open PRs into `daxzio/spack-packages` or use `davekeeshan/spack-packages` for bump branches.
6. Upstream merge title becomes `<pkg>: add vX.XX (#NNNN)`.
7. Only push / open PR when explicitly asked for builtin bumps.
8. After a bump branch is pushed or PR opened, return **spack-packages** to `develop` tracked against **`upstream/develop`**.

### spack-daxzio (this repo)

- Work on **`main` only** for routine bumps: edit, commit, `git push origin main`.
- Do **not** open PRs into `daxzio/spack-daxzio`.

### PR text

PR titles and bodies should read as maintainer-written work: **no** “Made with Grok Build”, Cursor, or other assistant/tool footers or sign-offs.

## Scope discipline

- Normal bump: **one file** (`package.py`), **one version line**.
- Do not touch unrelated packages or patches.
- Do not commit unless explicitly requested.

## Quick reference — davekeeshan packages

**spack-packages builtin:** yosys, verilator, icarus, verible, openfpgaloader, opensta, libgpiod, libftdi, surfer, xnedit, cudd

**spack-daxzio extras:** openocd, ghdl, icestorm, nextpnr, nextpnr-ice40, nextpnr-gowin, nextpnr-xilinx, prjxray, prjxray-db, py-apicula, py-fasm, py-pyjson5, arm-gnu-toolchain, sv2v, svlint, nvc, prjtrellis, radicle, riscv-openocd, stack, systemctl-labtool, ftdi-eeprom-writer, fast-double-parser, eqy, sby, xezim, gtkwave, accellera-uvm, verilator4

`verilator4` is pinned to Antmicro's unmerged four-state branch — bump by moving `commit=` to a newer tip of that branch, not a release tarball.