from itertools import permutations

from .models import Boxes


def get_product_orientations(product):
    """
    Return all unique orientations of a product.

    A product can be rotated inside the box, so we try
    every possible arrangement of its length, width and height.
    """
    dimensions = (
        product.length,
        product.width,
        product.height,
    )

    return list(set(permutations(dimensions)))


def boxes_overlap(item1, item2):
    """
    Check whether two placed rectangular products overlap.

    Each item is represented as:
    (x, y, z, length, width, height)
    """

    x1, y1, z1, l1, w1, h1 = item1
    x2, y2, z2, l2, w2, h2 = item2

    return not (
        x1 + l1 <= x2
        or x2 + l2 <= x1
        or y1 + w1 <= y2
        or y2 + w2 <= y1
        or z1 + h1 <= z2
        or z2 + h2 <= z1
    )


def can_place_product(position, dimensions, placed_products, box):
    """
    Check whether a product can be placed at a given position
    without exceeding the box boundaries or overlapping another product.
    """

    x, y, z = position
    length, width, height = dimensions

    # Check that the product stays inside the box.
    if (
        x + length > box.length
        or y + width > box.width
        or z + height > box.height
    ):
        return False

    new_item = (
        x,
        y,
        z,
        length,
        width,
        height,
    )

    # Check for collision with products already placed.
    for placed_product in placed_products:
        if boxes_overlap(new_item, placed_product):
            return False

    return True


def get_candidate_positions(placed_products):
    """
    Generate useful positions for placing the next product.

    We start with (0, 0, 0), then try positions directly beside
    already placed products.
    """

    positions = {(0, 0, 0)}

    for x, y, z, length, width, height in placed_products:
        positions.add((x + length, y, z))
        positions.add((x, y + width, z))
        positions.add((x, y, z + height))

    return positions


def can_pack_products(products, box):
    """
    Determine whether all products can physically fit inside the box.

    Products are placed one at a time. Each product can be rotated,
    and every placement is checked for collisions.
    """

    # Place larger products first.
    products = sorted(
        products,
        key=lambda product: product.volume,
        reverse=True,
    )

    placed_products = []

    for product in products:
        product_placed = False

        orientations = get_product_orientations(product)
        candidate_positions = get_candidate_positions(
            placed_products
        )

        for orientation in orientations:
            for position in candidate_positions:

                if can_place_product(
                    position,
                    orientation,
                    placed_products,
                    box,
                ):
                    x, y, z = position
                    length, width, height = orientation

                    placed_products.append(
                        (
                            x,
                            y,
                            z,
                            length,
                            width,
                            height,
                        )
                    )

                    product_placed = True
                    break

            if product_placed:
                break

        # If this product cannot be placed,
        # the entire box is considered invalid.
        if not product_placed:
            return False

    return True


def get_best_boxes_for_order(products):
    """
    Determine the lowest-cost box that can fit all products
    while satisfying weight, volume and physical packing constraints.
    """

    if not products:
        return None

    # Calculate total weight and volume of the order.
    total_weight = sum(
        product.weight
        for product in products
    )

    total_volume = sum(
        product.volume
        for product in products
    )

    available_boxes = Boxes.objects.all()

    valid_boxes = []

    for box in available_boxes:

        # 1. Check maximum weight capacity.
        if box.max_weight < total_weight:
            continue

        # 2. Check total volume.
        if box.volume < total_volume:
            continue

        # 3. Check whether every individual product
        # can fit in the box in some orientation.
        individual_products_fit = True

        for product in products:
            product_fits = False

            for orientation in get_product_orientations(product):
                length, width, height = orientation

                if (
                    length <= box.length
                    and width <= box.width
                    and height <= box.height
                ):
                    product_fits = True
                    break

            if not product_fits:
                individual_products_fit = False
                break

        if not individual_products_fit:
            continue

        # 4. Check whether all products can actually
        # be packed together without overlapping.
        if not can_pack_products(products, box):
            continue

        valid_boxes.append(box)

    # No suitable box found.
    if not valid_boxes:
        return None

    # Select the cheapest valid box.
    return min(
        valid_boxes,
        key=lambda box: box.cost,
    )