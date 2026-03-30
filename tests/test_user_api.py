import allure

from api_testing.models import ApiMessage, UserModel
from api_testing.user_requests import UserApi
from tests.test_base import BaseApiTest


@allure.epic('Petstore API')
@allure.feature('User')
class TestUserApi(BaseApiTest):
    def setup_method(self):
        self.api = UserApi()
        self.user_id = self.unique_number()
        self.username = f'student_user_{self.user_id}'
        self.user = UserModel(
            id=self.user_id,
            username=self.username,
            firstName='Test',
            lastName='User',
            email=f'{self.username}@example.com',
            password='password123',
            phone='+79999999999',
            userStatus=1,
        )

    def teardown_method(self):
        self.api.delete_user(self.username, expected_status=(200, 404))

    @allure.story('CRUD for user')
    @allure.title('Create, read, update and delete a user')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_user_crud(self):
        with allure.step('Create user through POST /user'):
            create_response = self.api.create_user(self.user)
            create_body = ApiMessage.model_validate(create_response.json())
            allure.attach(self.user.model_dump_json(indent=2), 'request_user.json', allure.attachment_type.JSON)
            allure.attach(create_response.text, 'create_response.json', allure.attachment_type.JSON)
            assert create_body.code == 200

        with allure.step('Read user through GET /user/{username}'):
            get_response = self.api.get_user(self.username)
            actual_user = UserModel.model_validate(get_response.json())
            allure.attach(get_response.text, 'get_response.json', allure.attachment_type.JSON)
            assert actual_user.username == self.username
            assert actual_user.email == self.user.email

        with allure.step('Update user through PUT /user/{username}'):
            updated_user = self.user.model_copy(update={
                'firstName': 'Updated',
                'email': f'updated_{self.username}@example.com',
            })
            update_response = self.api.update_user(self.username, updated_user)
            update_body = ApiMessage.model_validate(update_response.json())
            allure.attach(updated_user.model_dump_json(indent=2), 'updated_user.json', allure.attachment_type.JSON)
            allure.attach(update_response.text, 'update_response.json', allure.attachment_type.JSON)
            assert update_body.code == 200

        with allure.step('Verify updated user data'):
            after_update = UserModel.model_validate(self.api.get_user(self.username).json())
            assert after_update.firstName == 'Updated'
            assert after_update.email == f'updated_{self.username}@example.com'

        with allure.step('Delete user through DELETE /user/{username}'):
            delete_response = self.api.delete_user(self.username)
            delete_body = ApiMessage.model_validate(delete_response.json())
            allure.attach(delete_response.text, 'delete_response.json', allure.attachment_type.JSON)
            assert delete_body.code == 200

        with allure.step('Verify deleted user is not found'):
            not_found_response = self.api.get_user(self.username, expected_status=(404,))
            not_found_body = not_found_response.json()
            allure.attach(not_found_response.text, 'not_found_response.json', allure.attachment_type.JSON)
            assert not_found_body['type'] == 'error'
