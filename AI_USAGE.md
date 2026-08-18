# AI Usage

## AI Tools Used

I used **ChatGPT** as an AI-assisted development tool during this assignment.

The AI was used for:

* Reviewing the initial box-selection algorithm
* Identifying potential weaknesses in the logic
* Suggesting improvements to product rotation handling
* Reviewing and designing test cases
* Reviewing the Django API implementation
* Debugging a failing test
* Reviewing the final test structure
* Preparing project documentation

## Initial Algorithm Review

I provided my initial `get_best_boxes_for_order()` implementation to ChatGPT and asked for the box-selection logic to be improved.

The initial implementation checked:

* Total order weight
* Total order volume
* Whether each product individually fit inside a box
* Box cost

The AI identified that checking whether products individually fit does not necessarily prove that multiple products can physically be arranged together.

### Output Considered

The AI suggested implementing a more advanced 3D packing algorithm involving:

* Product rotations
* Product positions
* Collision detection
* Candidate positions
* Backtracking

### Decision

I initially explored this approach, but after reviewing the assignment requirements, I decided that a full 3D packing solver was unnecessary for the scope of this assignment.

I therefore simplified the implementation and kept the following constraints:

1. Empty order handling
2. Total weight
3. Total volume
4. Product dimensions
5. Product rotation
6. Lowest-cost valid box

This kept the implementation easier to understand, test, and explain.

## Product Rotation

The original implementation used sorted dimensions to determine whether a product could fit.

The AI suggested explicitly checking possible rotations using Python's `itertools.permutations`.

The implementation was changed to generate unique product orientations and check each orientation against the box dimensions.

For example, a product with dimensions:

```text
10 × 5 × 3
```

can be checked in different orientations such as:

```text
10 × 5 × 3
10 × 3 × 5
5 × 10 × 3
5 × 3 × 10
3 × 10 × 5
3 × 5 × 10
```

This was accepted because it was simple, deterministic, and directly relevant to the assignment.

## Test Development

AI assistance was also used to help design test cases.

The test suite was developed incrementally.

The tests cover:

* Empty orders
* Cheapest valid box selection
* Weight constraints
* Volume constraints
* Product dimensions
* Product rotation
* Multiple products
* No available box
* Valid API requests
* Empty product IDs
* Invalid JSON
* Nonexistent products
* No suitable box
* API status response

## Mistake Found During Testing

One of the initial volume test cases failed.

The test expected the medium box to be selected, but the algorithm selected the large box.

The failing result was:

```text
AssertionError:
<Boxes: Boxes object (3)> != <Boxes: Boxes object (2)>
```

The issue was with the **test data**, not the box-selection implementation.

The original test scenario did not represent the intended volume-only condition because the products also could not physically fit together within the expected medium box.

The test data was changed to create a clearer volume constraint scenario.

After the correction, all 11 box-selection tests passed.

## API Testing

AI assistance was used to create API tests for the Django recommendation endpoint.

The API tests verify:

* Valid POST requests
* Empty product ID lists
* Invalid JSON
* Nonexistent product IDs
* No suitable box
* GET API status response

During testing, the GET test initially expected HTTP 405.

However, the actual implementation intentionally supports GET requests and returns an API status message with HTTP 200.

The test was therefore corrected to reflect the actual intended API behavior rather than changing working application behavior simply to satisfy the test.

## Output Rejected or Modified

I did not blindly accept all AI-generated suggestions.

The following were rejected or modified:

### 1. Additional project structure

The AI initially suggested creating a separate service layer such as:

```text
services/
    box_selector.py
```

I rejected this because the assignment is small and the existing project structure already had `boxes/utils.py` for the core logic.

The box-selection logic remained in:

```text
boxes/utils.py
```

### 2. Full 3D backtracking algorithm

A more advanced 3D packing and backtracking implementation was explored.

I decided not to use it in the final implementation because it was more complex than necessary for the assignment requirements.

### 3. Misleading packing test

A test was considered that was intended to prove that products could not physically be packed together.

On review, the proposed example was actually rejected earlier by the total-volume check.

Therefore, it was not used as evidence that the packing algorithm worked.

This was intentionally removed rather than keeping a test whose name did not match what it actually tested.

## Verification of Final Code

The final implementation was verified using Django's built-in test framework:

```bash
python manage.py test boxes
```

The final test run produced:

```text
Found 17 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
.................
----------------------------------------------------------------------
Ran 17 tests in 0.049s

OK
Destroying test database for alias 'default'...
```

Final result:

* **17 tests discovered**
* **17 tests passed**
* **0 tests failed**
* **No Django system check issues**

The API was also manually tested using a POST request containing product IDs.

The API returned HTTP 200 and successfully recommended a box:

```json
{
    "success": true,
    "message": "Box found successfully.",
    "recommended_box": {
        "id": 2,
        "name": "Medium Box",
        "cost": 2.36,
        "max_weight": 10.0
    }
}
```

## Final Implementation Decision

The final implementation uses a deterministic rule-based approach rather than a machine-learning model.

The selection logic considers:

* Product weight
* Product volume
* Product dimensions
* Product rotation
* Box maximum weight
* Box internal dimensions
* Box cost

The final approach was chosen because it is simple, explainable, and appropriate for the scope of the assignment.
