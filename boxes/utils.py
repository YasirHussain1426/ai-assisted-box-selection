from itertools import permutations

from .models import Boxes


def get_product_orientations(product):
    """Return all unique orientations of a product."""
    return set(permutations([
        product.length,
        product.width,
        product.height,
    ]))


def product_fits_in_box(product, box):
    """Check whether a product fits in the box in any orientation."""

    for length, width, height in get_product_orientations(product):
        if (
            length <= box.length
            and width <= box.width
            and height <= box.height
        ):
            return True

    return False


def get_best_boxes_for_order(products):
    """
    Return the lowest-cost box that satisfies the order's
    weight, volume, and product-dimension requirements.
    """

    if not products:
        return None

    total_weight = sum(
        product.weight for product in products
    )

    total_volume = sum(
        product.volume for product in products
    )

    valid_boxes = []

    for box in Boxes.objects.all():

        # Weight constraint
        if box.max_weight < total_weight:
            continue

        # Volume constraint
        if box.volume < total_volume:
            continue

        # Dimension constraint with product rotation
        if not all(
            product_fits_in_box(product, box)
            for product in products
        ):
            continue

        valid_boxes.append(box)

    if not valid_boxes:
        return None

    return min(
        valid_boxes,
        key=lambda box: box.cost,
    )