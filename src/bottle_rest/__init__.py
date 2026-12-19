from json import dumps
from json import loads
from functools import wraps

from bottle import request
from bottle import response
from bottle import HTTPError

PRIMITIVE_TYPES = {bool, int, float, str}


def pretty_dump(fn):
    """
    Decorator used to output prettified JSON.

    ``response.content_type`` is set to ``application/json; charset=utf-8``.

    Args:
        fn (fn pointer): Function returning any basic python data structure.

    Returns:
        str: Data converted to prettified JSON.
    """

    @wraps(fn)
    def pretty_dump_wrapper(*args, **kwargs):
        response.content_type = "application/json; charset=utf-8"

        return dumps(fn(*args, **kwargs), indent=4, separators=(",", ": "))

    return pretty_dump_wrapper


def decode_json_body():
    """
    Decode ``bottle.request.body`` to JSON.

    Returns:
        obj: Structure decoded by ``json.loads()``.

    Raises:
        HTTPError: 400 in case the data was malformed.
    """
    raw_data = request.body.read() or "{}"

    try:
        return loads(raw_data)
    except ValueError as e:
        raise HTTPError(400, e.__str__())


def encode_json_body(data):
    """
    Return prettified JSON `data`, set ``response.content_type`` to
    ``application/json; charset=utf-8``.

    Args:
        data (any): Any basic python data structure.

    Returns:
        str: Data converted to prettified JSON.
    """
    # support for StringIO / file - like objects
    if hasattr(data, "read"):
        return data

    response.content_type = "application/json; charset=utf-8"

    return dumps(data, indent=4, separators=(",", ": "))


def handle_type_error(fn):
    """
    Convert ``TypeError`` to ``bottle.HTTPError`` with ``400`` code and message
    about wrong parameters.

    Raises:
        HTTPError: 400 in case too many/too little function parameters were \
                   given.
    """

    @wraps(fn)
    def handle_type_error_wrapper(*args, **kwargs):
        def any_match(string_list, obj):
            return filter(lambda x: x in obj, string_list)

        try:
            return fn(*args, **kwargs)
        except TypeError as e:
            message = e.__str__()
            str_list = [
                "takes exactly",
                "got an unexpected",
                "takes no argument",
            ]
            if fn.__name__ in message and any_match(str_list, message):
                raise HTTPError(400, message)

            raise  # This will cause 500: Internal server error

    return handle_type_error_wrapper


def json_to_params(fn=None, return_json=True):
    """
    Convert JSON in the body of the request to the parameters for the wrapped
    function.

    If the JSON is list, add it to ``*args``.

    If dict, add it to ``**kwargs`` in non-rewrite mode (no key in ``**kwargs``
    will be overwritten).

    If single value, add it to ``*args``.

    Args:
        return_json (bool, default True): Should the decorator automatically
                    convert returned value to JSON?
    """

    def json_to_params_decorator(fn):
        @handle_type_error
        @wraps(fn)
        def json_to_params_wrapper(*args, **kwargs):
            data = decode_json_body()

            if type(data) in [tuple, list]:
                args = list(args) + data
            elif type(data) == dict:
                add_missing_parameters(kwargs, data)
            elif type(data) in PRIMITIVE_TYPES:
                args = list(args)
                args.append(data)

            if not return_json:
                return fn(*args, **kwargs)

            return encode_json_body(fn(*args, **kwargs))

        return json_to_params_wrapper

    if fn:  # python decorator with optional parameters bukkake
        return json_to_params_decorator(fn)

    return json_to_params_decorator


def add_missing_parameters(kwargs, data):
    """
    Add items from `data` to `kwargs`, but never replace a key that is already
    there.

    Bottle puts the parameters parsed from the route to `kwargs` first, so
    a field of the same name sent in the request can't override them.

    Args:
        kwargs (dict): Parameters for the wrapped function, changed in place.
        data (dict): Parameters parsed from the request.
    """
    for key in set(data.keys()) - set(kwargs.keys()):
        kwargs[key] = data[key]


def json_to_data(fn=None, return_json=True):
    """
    Decode JSON from the request and add it as ``data`` parameter for wrapped
    function.

    Args:
        return_json (bool, default True): Should the decorator automatically
                    convert returned value to JSON?
    """

    def json_to_data_decorator(fn):
        @handle_type_error
        @wraps(fn)
        def get_data_wrapper(*args, **kwargs):
            kwargs["data"] = decode_json_body()

            if not return_json:
                return fn(*args, **kwargs)

            return encode_json_body(fn(*args, **kwargs))

        return get_data_wrapper

    if fn:  # python decorator with optional parameters bukkake
        return json_to_data_decorator(fn)

    return json_to_data_decorator


def form_to_params(fn=None, return_json=True):
    """
    Convert bottle forms request to parameters for the wrapped function.

    The form fields are added to ``**kwargs`` in non-rewrite mode (no key in
    ``**kwargs`` will be overwritten), so the parameters from the route can't
    be replaced by the request.

    Args:
        return_json (bool, default True): Should the decorator automatically
                    convert returned value to JSON?
    """

    def forms_to_params_decorator(fn):
        @handle_type_error
        @wraps(fn)
        def forms_to_params_wrapper(*args, **kwargs):
            add_missing_parameters(kwargs, dict(request.forms))

            if not return_json:
                return fn(*args, **kwargs)

            return encode_json_body(fn(*args, **kwargs))

        return forms_to_params_wrapper

    if fn:  # python decorator with optional parameters bukkake
        return forms_to_params_decorator(fn)

    return forms_to_params_decorator


def get_to_params(fn=None, return_json=True):
    """
    Convert bottle get parameters to parameters for the wrapped function.

    Some of the JavaScript libraries don't work well with sending the
    JSON body via GET request, so you can use this.

    The query parameters are added to ``**kwargs`` in non-rewrite mode (no key
    in ``**kwargs`` will be overwritten), so the parameters from the route
    can't be replaced by the request.

    Args:
        return_json (bool, default True): Should the decorator automatically
                    convert returned value to JSON?
    """

    def get_to_params_decorator(fn):
        @handle_type_error
        @wraps(fn)
        def forms_to_params_wrapper(*args, **kwargs):
            add_missing_parameters(kwargs, dict(request.query.decode()))

            if not return_json:
                return fn(*args, **kwargs)

            return encode_json_body(fn(*args, **kwargs))

        return forms_to_params_wrapper

    if fn:  # python decorator with optional parameters bukkake
        return get_to_params_decorator(fn)

    return get_to_params_decorator
