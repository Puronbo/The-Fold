# Deploying and running the Fold

This page answers one question: after you push, what happens, and what
do you still have to click?

Short answer: two workflows run on every push to `main`. One checks the
library and the notes. The other builds a static site and publishes it to
GitHub Pages. Neither one needs a secret, a server or a service. You do
not have to click anything after the first push, provided Pages is set to
the GitHub Actions source. The workflow tries to set it.

## What runs, and when

| workflow | file | trigger | what it does |
|---|---|---|---|
| Proof audit | `.github/workflows/proof-audit.yml` | push, pull request, manual | builds the Lean library, runs the axiom census over every theorem, runs `check.py`, runs the machine learning tests |
| Site | `.github/workflows/pages.yml` | push to `main`, manual | runs `check.py`, builds `site/`, publishes it to GitHub Pages |

A pull request gets the proof audit only. A merge to `main` gets both.

## The one-time settings

| setting | value | why |
|---|---|---|
| Settings → Pages → Source | GitHub Actions | the site workflow publishes an artifact, not a branch |
| Actions → General → Workflow permissions | read and write | the artifact upload needs it on older repositories |

The site workflow calls `actions/configure-pages` with `enablement: true`,
so it can turn Pages on by itself. If your organisation blocks that, set
the source by hand once. After that, a push is the whole deploy.

## What the site is

`python3 tools/build_site.py` writes one folder:

```
site/index.html      the entry page: the paper, the notes, the models, and the zone counts
site/<note>.html     one page per Markdown note
site/ml-README.html  a nested note is flattened with a dash
site/*.html          the nine models, copied unchanged
site/the-fold.pdf    the paper, copied unchanged
site/.nojekyll       so Pages serves the folder as it is
```

The pages carry their own style sheet and no script, no font and no image
from another host. They open from a file manager, from a disk, or from a
static host. The build reads the notes, so the site cannot drift from them
unless someone forgets to rebuild.

`python3 tools/build_site.py --check` rebuilds into a temporary folder and
compares. It exits non-zero when `site/` is out of date. `make site-check`
does the same, and it is the guard to run before a release.

## Local commands

```
make            # list the targets
make all        # build, check, audit, test, site
make check      # the corpus gates
make test       # every test in tests/
make audit      # the axiom census
make ml         # the machine learning report
make site       # build site/
make site-check # fail if site/ is out of date
make serve      # serve site/ on http://localhost:8000
make pdf        # typeset the paper, two passes
```

## What each tool needs

| tool | needed for | note |
|---|---|---|
| `python3` 3.10 or newer | every check, the site, the tests | no packages beyond the standard library |
| `lake` and `lean` | `make build`, `make audit` | the pinned toolchain in `lean-toolchain`; install with `elan` |
| `pdflatex` | `make pdf` | TeX Live; not needed by either workflow |

Nothing here downloads a package. The Lean library imports only `Init`,
so `lake build` fetches no Mathlib.

## Reproducing a run from nothing

```
git clone https://github.com/Puronbo/The-Fold.git
cd The-Fold
make check        # gates
make site         # the site, no network
make serve        # look at it
```

For the library as well:

```
curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y
source "$HOME/.elan/env"
make all
```

That is the whole setup. There is no step that needs this chat, a private
key or a service account.

## Limits

- The deploy publishes a static site. There is no database and no form.
- The site workflow does not run the Lean build, so a broken proof does not
  block the site. The proof audit runs beside it and goes red on its own.
- GitHub Pages serves one repository at one URL. A custom domain is a
  setting in Pages, not a file in this repository.
