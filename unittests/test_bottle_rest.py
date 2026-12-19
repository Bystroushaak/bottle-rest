#! /usr/bin/env python
# -*- coding: utf-8 -*-
#
# Interpreter version: python 2.7
#
# Imports =====================================================================
import sys
try:
    from StringIO import StringIO
except ImportError:
    from io import StringIO

import bottle
import pytest
from io import BytesIO
from wsgiref.util import setup_testing_defaults

sys.path = ['src/bottle_rest'] + sys.path
import bottle_rest
from bottle_rest import HTTPError


# Functions & classes =========================================================
class MockRequest:
    def __init__(self, json):
        self.body = StringIO(json)
        self.forms = {}


def test_decode_json_body():
    bottle_rest.request = MockRequest('{"hello": "there"}')

    assert bottle_rest.decode_json_body() == {"hello": "there"}

    with pytest.raises(HTTPError):
        bottle_rest.request = MockRequest('{')
        bottle_rest.decode_json_body()


def test_encode_json_body():
    assert bottle_rest.encode_json_body({"one": 1}) == '''{
    "one": 1
}'''


def test_handle_type_error():
    @bottle_rest.handle_type_error
    def too_much_parameters(one):
        pass

    with pytest.raises(HTTPError):
        too_much_parameters("one", "two")

    @bottle_rest.handle_type_error
    def too_few_parameters(one, two, three):
        pass

    with pytest.raises(HTTPError):
        too_few_parameters("one")

    @bottle_rest.handle_type_error
    def exactly_right_ammount_of_parameters(one):
        pass

    assert exactly_right_ammount_of_parameters("one") is None


# json_to_params tests ========================================================
def test_json_to_params():
    bottle_rest.request = MockRequest('{"param": 2}')

    @bottle_rest.json_to_params
    def json_to_params_test(param):
        return param * 2

    assert json_to_params_test() == "4"  # serialized to json


def test_json_to_params_no_json_parameter():
    bottle_rest.request = MockRequest('{"param": 2}')

    @bottle_rest.json_to_params(return_json=False)
    def json_to_params_test_no_json(param):
        return param * 2

    assert json_to_params_test_no_json() == 4


def test_json_to_params_list():
    bottle_rest.request = MockRequest('[2]')  # different parameter is used

    @bottle_rest.json_to_params
    def json_to_params_test(param):
        return param * 2

    assert json_to_params_test() == "4"


def test_json_to_params_value():
    bottle_rest.request = MockRequest('2')  # different parameter is used

    @bottle_rest.json_to_params
    def json_to_params_test(param):
        return param * 2

    assert json_to_params_test() == "4"


def test_json_to_params_bad_keyword():
    bottle_rest.request = MockRequest('{"nope": 1}')

    @bottle_rest.json_to_params
    def json_to_params_test(param):
        return param * 2

    with pytest.raises(HTTPError):
        json_to_params_test()


# json_to_data tests ==========================================================
def test_json_to_data():
    bottle_rest.request = MockRequest('2')

    @bottle_rest.json_to_data
    def json_to_data_test(data):
        return data * 2

    assert json_to_data_test() == "4"


def test_json_to_data_no_json_parameter():
    bottle_rest.request = MockRequest('2')

    @bottle_rest.json_to_data(return_json=False)  # don't convert result to JSON
    def json_to_data_test(data):
        return data * 2

    assert json_to_data_test() == 4


def test_json_to_data_error_too_few():
    bottle_rest.request = MockRequest('2')

    @bottle_rest.json_to_data
    def json_to_data_test():
        pass

    with pytest.raises(HTTPError):
        json_to_data_test()


def test_json_to_data_error_too_many():
    bottle_rest.request = MockRequest('2')

    @bottle_rest.json_to_data
    def json_to_data_test(one, two):
        pass

    with pytest.raises(HTTPError):
        json_to_data_test()


# form_to_params tests ========================================================
def test_form_to_params():
    bottle_rest.request = MockRequest('""')
    bottle_rest.request.forms = {"param": 2}

    @bottle_rest.form_to_params
    def form_to_params_test(param):
        return param * 2

    assert form_to_params_test() == "4"


def test_form_to_params_no_json_parameter():
    bottle_rest.request = MockRequest('""')
    bottle_rest.request.forms = {"param": 2}

    # don't convert result to JSON
    @bottle_rest.form_to_params(return_json=False)
    def form_to_params_test(param):
        return param * 2

    assert form_to_params_test() == 4


# route parameter tests =======================================================
def send_request(app, method, path, query="", body=b"", content_type=""):
    """
    Send one request through real Bottle routing and return the response body.
    """
    environ = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "QUERY_STRING": query,
        "CONTENT_TYPE": content_type,
        "CONTENT_LENGTH": str(len(body)),
        "wsgi.input": BytesIO(body),
    }
    setup_testing_defaults(environ)

    def start_response(status, headers, exc_info=None):
        pass

    return b"".join(app(environ, start_response)).decode("utf-8")


@pytest.fixture
def account_app(monkeypatch):
    # the tests above replace the module level request with a mock
    monkeypatch.setattr(bottle_rest, "request", bottle.request)

    def build_app(decorator):
        app = bottle.Bottle()

        @app.route("/acct/<uid>", method=["GET", "POST"])
        @decorator(return_json=False)
        def account(uid, note=""):
            return uid + note

        return app

    return build_app


def test_form_to_params_keeps_route_parameter(account_app):
    app = account_app(bottle_rest.form_to_params)
    form = "application/x-www-form-urlencoded"

    assert send_request(app, "POST", "/acct/alice") == "alice"
    assert send_request(app, "POST", "/acct/alice", "", b"uid=victim", form) == "alice"


def test_get_to_params_keeps_route_parameter(account_app):
    app = account_app(bottle_rest.get_to_params)

    assert send_request(app, "GET", "/acct/alice") == "alice"
    assert send_request(app, "GET", "/acct/alice", "uid=victim") == "alice"


def test_json_to_params_keeps_route_parameter(account_app):
    app = account_app(bottle_rest.json_to_params)
    body = b'{"uid": "victim"}'
    json = "application/json"

    assert send_request(app, "POST", "/acct/alice", "", body, json) == "alice"


def test_other_fields_are_still_passed(account_app):
    form = "application/x-www-form-urlencoded"

    app = account_app(bottle_rest.form_to_params)
    assert send_request(app, "POST", "/acct/alice", "", b"note=+ok", form) == "alice ok"

    app = account_app(bottle_rest.get_to_params)
    assert send_request(app, "GET", "/acct/alice", "note=+ok") == "alice ok"
