# mdtoc

CLI Python qui insere et met a jour le sommaire d'un fichier Markdown via les titres `#` a `######`.

## Installation

```bash
pip install -e .
```

## Usage

```bash
mdtoc README.md
mdtoc docs/a.md docs/b.md
mdtoc --check README.md
```

- `mdtoc README.md` reecrit le fichier avec le sommaire entre `<!-- mdtoc:start -->` et `<!-- mdtoc:end -->`.
- `--check` echoue (code 1) si le sommaire est absent ou perime, sans modifier le fichier.

Exemple de sommaire genere :

```md
<!-- mdtoc:start -->
- [Titre](#titre)
  - [Sous-titre](#sous-titre)
<!-- mdtoc:end -->
```

## Developpement

```bash
pip install pytest
pytest -q
```
