from api_testing.base_request import BASE_URL_PETSTORE, BaseRequest
from api_testing.models import UserModel


class UserApi(BaseRequest):
    def __init__(self):
        super().__init__(BASE_URL_PETSTORE)

    def create_user(self, user: UserModel):
        return self.post('user', user.model_dump(mode='json'))

    def get_user(self, username: str, expected_status=(200,)):
        return self.get(f'user/{username}', expected_status=expected_status)

    def update_user(self, username: str, user: UserModel):
        return self.put(f'user/{username}', user.model_dump(mode='json'))

    def delete_user(self, username: str, expected_status=(200,)):
        return self.delete(f'user/{username}', expected_status=expected_status)
