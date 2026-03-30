from api_testing.base_request import BASE_URL_PETSTORE, BaseRequest
from api_testing.models import OrderModel


class StoreApi(BaseRequest):
    def __init__(self):
        super().__init__(BASE_URL_PETSTORE)

    def get_inventory(self):
        return self.get('store/inventory')

    def create_order(self, order: OrderModel):
        return self.post('store/order', order.model_dump(mode='json'), expected_status=(200,))

    def get_order(self, order_id: int, expected_status=(200,)):
        return self.get(f'store/order/{order_id}', expected_status=expected_status)

    def delete_order(self, order_id: int, expected_status=(200,)):
        return self.delete(f'store/order/{order_id}', expected_status=expected_status)
