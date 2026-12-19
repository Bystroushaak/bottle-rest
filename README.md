# bottle-rest

[![PyPI](https://img.shields.io/pypi/v/bottle-rest.svg)](https://pypi.org/project/bottle-rest/)
[![Downloads](https://img.shields.io/pypi/dm/bottle-rest.svg)](https://pypi.org/project/bottle-rest/)
[![Issues](https://img.shields.io/github/issues/Bystroushaak/bottle-rest.svg)](https://github.com/Bystroushaak/bottle-rest/issues)
![License](https://img.shields.io/pypi/l/bottle-rest.svg)

Decorators that make it easier to write REST applications with the
[Bottle](https://bottlepy.org) web framework.

## What is it

`bottle-rest` is a collection of decorators which transform incoming data to
parameters of your Bottle functions and outgoing data to JSON.

Usually, when you write a simple JSON REST API in Bottle, you have to work with
the `request` object, decode the JSON body, do something with the decoded
structure and return JSON encoded data. That is fine once, but it gets
annoying when you build something bigger and repeat the steps again and again.

So instead of code like this:

```python
import json
from bottle import post, request, HTTPError

@post("/somepath")
def handler():
    if "somevar" not in request.json:
        raise HTTPError(400, "'somevar' parameter is required!")

    return json.dumps(database[request.json["somevar"]])
```

you can write just:

```python
from bottle import post
from bottle_rest import json_to_params

@post("/somepath")
@json_to_params
def handler(somevar):
    return database[somevar]
```

Bottle converts returned dicts to JSON by itself, but not other types. That's
why the decorators convert the returned value explicitly (and pretty print it).

## Decorators

All of them convert the value returned by the wrapped function to JSON, unless
you pass `return_json=False`. A missing or unexpected parameter results in
`400 Bad Request` instead of `500`.

Parameters from the request are added in non-rewrite mode: a parameter parsed
from the route (`/acct/<uid>`) is never replaced by a field of the same name
sent in the request.

### `json_to_params`

Maps the decoded JSON body to the parameters of your function:

- a dictionary is mapped to `**kwargs`,
- a list or a basic type is added at the end of `*args`.

For the function in the example above, you can send

```json
{"somevar": "somevalue"}
```

or `["somevalue"]` or `"somevalue"`, with the same result.

### `json_to_data`

Works like `json_to_params`, except that it puts all the decoded data into the
`data` parameter of your function, so make sure you have it defined. Useful
for bigger sets of data, which would be impractical to put into parameters.

### `form_to_params`

Works like `json_to_params`, but maps the form fields of a `POST` request
instead of a JSON body.

### `get_to_params`

Maps the query parameters of a `GET` request. Useful mostly for JavaScript
libraries which can't send JSON in the body.

### `pretty_dump`

Converts the returned value to pretty printed JSON and sets the content type to
`application/json; charset=utf-8`.

## Installation

```
pip install bottle-rest
```

## Development

The project uses [uv](https://docs.astral.sh/uv/). To run the tests:

```
uv run pytest
```

To build the package:

```
uv build
```

The version is taken from the first heading in `CHANGES.md`.

## License

MIT, see [LICENSE.txt](LICENSE.txt).
