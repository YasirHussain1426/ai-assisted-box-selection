from django.test import TestCase
from django.urls import reverse

from .models import Boxes, Product
from .utils import get_best_boxes_for_order


class BoxSelectionTests(TestCase):

    def setUp(self):
        """
        Create reusable boxes for the tests.
        """

        self.small_box = Boxes.objects.create(
            name="Small Box",
            length=20,
            width=20,
            height=20,
            max_weight=5,
            cost=10.00,
        )

        self.medium_box = Boxes.objects.create(
            name="Medium Box",
            length=30,
            width=30,
            height=30,
            max_weight=10,
            cost=20.00,
        )

        self.large_box = Boxes.objects.create(
            name="Large Box",
            length=50,
            width=50,
            height=50,
            max_weight=20,
            cost=30.00,
        )

    def test_empty_order_returns_none(self):
        """An empty order should return None."""

        result = get_best_boxes_for_order([])

        self.assertIsNone(result)

    def test_single_product_selects_cheapest_fitting_box(self):
        """
        If multiple boxes can contain the product,
        the cheapest valid box should be selected.
        """

        product = Product.objects.create(
            name="Small Product",
            length=10,
            width=10,
            height=10,
            weight=1,
        )

        result = get_best_boxes_for_order([product])

        self.assertEqual(result, self.small_box)

    def test_product_too_heavy_for_small_box(self):
        """
        A box that cannot handle the product weight
        should be rejected.
        """

        product = Product.objects.create(
            name="Heavy Product",
            length=10,
            width=10,
            height=10,
            weight=6,
        )

        result = get_best_boxes_for_order([product])

        self.assertEqual(result, self.medium_box)

    def test_product_too_large_for_all_boxes(self):
        """
        A product that is larger than every available box
        should result in None.
        """

        product = Product.objects.create(
            name="Oversized Product",
            length=60,
            width=60,
            height=60,
            weight=5,
        )

        result = get_best_boxes_for_order([product])

        self.assertIsNone(result)

    def test_product_rotation_is_supported(self):
        """
        A product that fits only after rotation should
        still be accepted.
        """

        product = Product.objects.create(
            name="Rotated Product",
            length=25,
            width=20,
            height=20,
            weight=2,
        )

        result = get_best_boxes_for_order([product])

        self.assertEqual(result, self.medium_box)

    def test_total_volume_is_checked(self):
        """
        A box should be rejected when the total product volume
        exceeds the box volume.
        """

        products = []

        for i in range(9):
            products.append(
                Product.objects.create(
                    name=f"Product {i + 1}",
                    length=10,
                    width=10,
                    height=10,
                    weight=0.5,
                )
            )

        result = get_best_boxes_for_order(products)

        self.assertEqual(result, self.medium_box)

    def test_total_weight_is_checked(self):
        """
        The combined weight of all products must not exceed
        the box's maximum weight.
        """

        product1 = Product.objects.create(
            name="Product 1",
            length=10,
            width=10,
            height=10,
            weight=3,
        )

        product2 = Product.objects.create(
            name="Product 2",
            length=10,
            width=10,
            height=10,
            weight=3,
        )

        result = get_best_boxes_for_order(
            [product1, product2]
        )

        self.assertEqual(result, self.medium_box)

    def test_multiple_products_can_be_packed_together(self):
        """
        Multiple products that fit within the selected box
        should result in that box being selected.
        """

        product1 = Product.objects.create(
            name="Product 1",
            length=10,
            width=10,
            height=10,
            weight=1,
        )

        product2 = Product.objects.create(
            name="Product 2",
            length=10,
            width=10,
            height=10,
            weight=1,
        )

        result = get_best_boxes_for_order(
            [product1, product2]
        )

        self.assertEqual(result, self.small_box)

    def test_products_that_exceed_available_volume_are_rejected(self):
        """
        Products whose combined volume exceeds the available
        box volume should not use that box.
        """

        box = Boxes.objects.create(
            name="Limited Volume Box",
            length=10,
            width=10,
            height=10,
            max_weight=10,
            cost=5.00,
        )

        product1 = Product.objects.create(
            name="Product A",
            length=10,
            width=10,
            height=6,
            weight=1,
        )

        product2 = Product.objects.create(
            name="Product B",
            length=10,
            width=10,
            height=6,
            weight=1,
        )

        result = get_best_boxes_for_order(
            [product1, product2]
        )

        self.assertNotEqual(result, box)

    def test_cheapest_valid_box_is_selected(self):
        """
        When multiple boxes are valid, the lowest-cost box
        should be returned.
        """

        product = Product.objects.create(
            name="Product",
            length=15,
            width=15,
            height=15,
            weight=2,
        )

        result = get_best_boxes_for_order([product])

        self.assertEqual(result, self.small_box)

    def test_no_box_available_returns_none(self):
        """
        If no boxes are available, the function should return None.
        """

        Boxes.objects.all().delete()

        product = Product.objects.create(
            name="Product",
            length=10,
            width=10,
            height=10,
            weight=1,
        )

        result = get_best_boxes_for_order([product])

        self.assertIsNone(result)


class RecommendBoxAPITests(TestCase):

    def setUp(self):
        """
        Create test data for API tests.
        """

        self.box = Boxes.objects.create(
            name="API Test Box",
            length=20,
            width=20,
            height=20,
            max_weight=10,
            cost=5.00,
        )

        self.product = Product.objects.create(
            name="API Test Product",
            length=10,
            width=10,
            height=10,
            weight=2,
        )

        self.url = reverse("recommend-box")

    def test_recommend_box_with_valid_request(self):
        """
        A valid POST request should return the recommended box.
        """

        response = self.client.post(
            self.url,
            data={
                "product_ids": [self.product.id]
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)

        response_data = response.json()

        self.assertTrue(response_data["success"])

        self.assertEqual(
            response_data["recommended_box"]["id"],
            self.box.id,
        )

        self.assertEqual(
            response_data["recommended_box"]["name"],
            self.box.name,
        )

    def test_empty_product_ids_returns_bad_request(self):
        """
        An empty product_ids list should return HTTP 400.
        """

        response = self.client.post(
            self.url,
            data={
                "product_ids": []
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

        response_data = response.json()

        self.assertIn("error", response_data)

    def test_invalid_json_returns_bad_request(self):
        """
        Invalid JSON should return HTTP 400.
        """

        response = self.client.post(
            self.url,
            data='{"product_ids": [',
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

        response_data = response.json()

        self.assertEqual(
            response_data["error"],
            "Invalid JSON format.",
        )

    def test_nonexistent_product_ids_returns_not_found(self):
        """
        Product IDs that do not exist should return HTTP 404.
        """

        response = self.client.post(
            self.url,
            data={
                "product_ids": [99999]
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 404)

        response_data = response.json()

        self.assertEqual(
            response_data["error"],
            "No matching products found in the database.",
        )

    def test_no_suitable_box_returns_not_found(self):
        """
        If no box can accommodate the product,
        the API should return HTTP 404.
        """

        oversized_product = Product.objects.create(
            name="Oversized Product",
            length=100,
            width=100,
            height=100,
            weight=50,
        )

        response = self.client.post(
            self.url,
            data={
                "product_ids": [oversized_product.id]
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 404)

        response_data = response.json()

        self.assertFalse(response_data["success"])

        self.assertEqual(
            response_data["message"],
            "No suitable box found for the given products.",
        )

    def test_get_request_returns_api_status(self):
        """
        A GET request should confirm that the API is active
        and provide instructions for using the POST endpoint.
        """

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        response_data = response.json()

        self.assertEqual(
            response_data["status"],
            "API is active.",
        )

        self.assertIn(
            "instructions",
            response_data,
        )