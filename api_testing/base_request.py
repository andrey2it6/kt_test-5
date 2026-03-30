import json
import pprint
from typing import Iterable

import requests

BASE_URL_PETSTORE = 'https://petstore.swagger.io/v2'


class BaseRequest:
    def __init__(self, base_url: str = BASE_URL_PETSTORE):
        self.base_url = base_url.rstrip('/')

    def _request(self, method: str, endpoint: str, data=None, expected_status: Iterable[int] = (200,), params=None):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = {'Content-Type': 'application/json', 'Accept': 'application/json'}
        response = requests.request(method=method, url=url, json=data, params=params, headers=headers, timeout=30)

        pprint.pprint(f'{method} {url}')
        pprint.pprint(response.status_code)
        pprint.pprint(response.reason)
        try:
            pprint.pprint(response.json())
        except ValueError:
            pprint.pprint(response.text)
        pprint.pprint('**********')

        if response.status_code not in expected_status:
            raise AssertionError(
                f'Unexpected status code {response.status_code}. Expected one of {tuple(expected_status)}. '
                f'Body: {response.text}'
            )
        return response

    def get(self, endpoint: str, expected_status=(200,), params=None):
        return self._request('GET', endpoint, expected_status=expected_status, params=params)

    def post(self, endpoint: str, body, expected_status=(200, 201)):
        return self._request('POST', endpoint, data=body, expected_status=expected_status)

    def put(self, endpoint: str, body, expected_status=(200,)):
        return self._request('PUT', endpoint, data=body, expected_status=expected_status)

    def delete(self, endpoint: str, expected_status=(200,)):
        return self._request('DELETE', endpoint, expected_status=expected_status)

    @staticmethod
    def as_json(response):
        return response.json()

    @staticmethod
    def as_text(response):
        try:
            return response.json().get('message', response.text)
        except (ValueError, json.JSONDecodeError, AttributeError):
            return response.text
