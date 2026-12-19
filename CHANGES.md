# Changelog

## 0.6.3

- Dropped support for Python < 3.10.

## 0.6.2

- Documentation moved from Sphinx / Read the Docs to `README.md`.
- `README` and `CHANGES` converted from reStructuredText to Markdown.
- Development dependencies upgraded. No change in the package itself.

## 0.6.1

- Security fix: a form field (`@form_to_params`) or a query parameter (`@get_to_params`) can no longer replace a parameter parsed from the route. Both now behave like `@json_to_params`. Reported by Nuryudi BREAKDOWN ([@bakayaroww](https://github.com/bakayaroww)).
- Packaging migrated from `setup.py` to `pyproject.toml` and `uv`.

## 0.6.0

- Added `@get_to_params`.
- Code reformatted.
- Removed support for py2.7.

## 0.5.2

- Change in the JSON imports that makes it easier to override the json encoder/decoder, if necessary. (by https://github.com/eevleevs in #11)

## 0.5.1

- Provided default for raw_data (by https://github.com/eevleevs in #10)

## 0.5.0

- Added support for python 3 (#9).
- Added support for file-like objects (#7).

## 0.4.3

- Fixed separator in JSON prettify.

## 0.4.2

- Fixed #8 - deprecation warning when accessing the Exception.message property.

## 0.4.1

- Merged #5 to fix `docs/__init__.py`, which didn't work at Python 3.
- Rewritten `docs/__init__.py`, when the merge for Python 3 broken Python 2 support.

## 0.4.0

- Added `pretty_dump()` decorator.

## 0.3.2

- Fixed bug in @wraps, caused by some strange python behaviour.

## 0.3.1

- Fixed bug in documentation.

## 0.3.0

- As suggested in #3 - project renamed from `rbottle` to `bottle-rest`.

## 0.2.0

- Fixed some bugs, added optional return_json=True parameters.
- Added pretty print for returned JSON.

## 0.1.0

- Project created.
