import allure

from api_testing.models import ApiMessage, OrderModel
from api_testing.store_requests import StoreApi
from tests.test_base import BaseApiTest


@allure.epic('Petstore API')
@allure.feature('Store')
class TestStoreApi(BaseApiTest):
    def setup_method(self):
        self.api = StoreApi()
        self.order_id = self.unique_number()
        self.order = OrderModel(
            id=self.order_id,
            petId=1,
            quantity=1,
            shipDate='2026-03-30T10:00:00.000Z',
            status='placed',
            complete=False,
        )

    def teardown_method(self):
        self.api.delete_order(self.order_id, expected_status=(200, 404))

    @allure.story('Store inventory and order lifecycle')
    @allure.title('Read inventory, create order, read order and delete order')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_store_requests(self):
        with allure.step('Read inventory through GET /store/inventory'):
            inventory_response = self.api.get_inventory()
            inventory_body = inventory_response.json()
            allure.attach(inventory_response.text, 'inventory_response.json', allure.attachment_type.JSON)
            assert isinstance(inventory_body, dict)

        with allure.step('Create order through POST /store/order'):
            create_response = self.api.create_order(self.order)
            created_order = OrderModel.model_validate(create_response.json())
            allure.attach(self.order.model_dump_json(indent=2), 'request_order.json', allure.attachment_type.JSON)
            allure.attach(create_response.text, 'create_order_response.json', allure.attachment_type.JSON)
            assert created_order.id == self.order_id
            assert created_order.status == 'placed'

        with allure.step('Read order through GET /store/order/{orderId}'):
            get_response = self.api.get_order(self.order_id)
            actual_order = OrderModel.model_validate(get_response.json())
            allure.attach(get_response.text, 'get_order_response.json', allure.attachment_type.JSON)
            assert actual_order.id == self.order_id
            assert actual_order.petId == 1

        with allure.step('Delete order through DELETE /store/order/{orderId}'):
            delete_response = self.api.delete_order(self.order_id)
            delete_body = ApiMessage.model_validate(delete_response.json())
            allure.attach(delete_response.text, 'delete_order_response.json', allure.attachment_type.JSON)
            assert delete_body.code == 200

        with allure.step('Verify deleted order is not found'):
            not_found_response = self.api.get_order(self.order_id, expected_status=(404,))
            not_found_body = not_found_response.json()
            allure.attach(not_found_response.text, 'missing_order_response.json', allure.attachment_type.JSON)
            assert not_found_body['type'] == 'error'
