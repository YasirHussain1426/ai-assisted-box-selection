# AI-Assisted Box Selection System

A small Django-based system that recommends the most suitable shipping box for an ecommerce order.

The system considers:

* Product dimensions
* Product weight
* Box internal dimensions
* Box maximum weight capacity
* Box volume
* Box cost
* Product rotation

The recommended box is the **lowest-cost box that satisfies all implemented constraints**.

## Assignment Context

When an ecommerce customer places an order, the warehouse team needs to determine which shipping box should be used.

Each product has dimensions and weight, while each box has internal dimensions, maximum weight capacity, and cost.

This project implements a Django solution that receives product IDs and recommends a suitable box.

## Features

* Django-based implementation
* Product and box management through Django models
* Weight constraint checking
* Total volume constraint checking
* Product dimension checking
* Product rotation support
* Lowest-cost valid box selection
* JSON-based recommendation API
* Input validation and error handling
* Automated Django tests

## How Box Selection Works

The main selection logic is implemented in:

```text
boxes/utils.py
```

The selection process is:

```text
Order
  |
  v
Calculate total weight
  |
  v
Calculate total volume
  |
  v
Check available boxes
  |
  +--> Weight capacity sufficient?
  |
  +--> Volume sufficient?
  |
  +--> Does every product fit in at least one orientation?
  |
  v
Valid boxes
  |
  v
Select lowest-cost box
```

### 1. Weight Constraint

The total weight of all products is calculated.

A box is rejected when:

```text
box maximum weight < total order weight
```

### 2. Volume Constraint

The total volume of all products is calculated.

A box is rejected when:

```text
box volume < total product volume
```

### 3. Product Dimensions and Rotation

Products can be rotated inside a box.

For a product with dimensions:

```text
Length × Width × Height
```

the algorithm checks the possible orientations of those three dimensions and accepts the box if at least one orientation fits within the box's internal dimensions.

### 4. Cost Selection

After filtering invalid boxes, the system selects the valid box with the lowest cost.

## Project Structure

```text
AI-Assisted BSS/
│
├── boxes/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── utils.py
│   └── views.py
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── db.sqlite3
├── manage.py
├── README.md
├── AI_USAGE.md
└── TEST_OUTPUT.md
```

## Models

### Product

The `Product` model contains:

* `name`
* `length`
* `width`
* `height`
* `weight`

Product volume is calculated from its dimensions:

```text
length × width × height
```

### Boxes

The `Boxes` model contains:

* `name`
* `length`
* `width`
* `height`
* `max_weight`
* `cost`

Box dimensions represent the **internal dimensions** of the box.

Box volume is calculated from:

```text
length × width × height
```

## API

### Recommend a Box

**Endpoint**

```text
POST /api/recommend/
```

### Request

```json
{
    "product_ids": [1, 2]
}
```

`product_ids` contains the IDs of products stored in the database.

### Successful Response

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

### No Suitable Box

If no box satisfies the implemented constraints:

```json
{
    "success": false,
    "message": "No suitable box found for the given products."
}
```

### Invalid JSON

```json
{
    "error": "Invalid JSON format."
}
```

### Empty Product List

```json
{
    "error": "No product IDs provided. Please send a list of product_ids."
}
```

### Unknown Products

```json
{
    "error": "No matching products found in the database."
}
```

### API Status

A `GET` request to the endpoint returns an API status response:

```json
{
    "status": "API is active.",
    "instructions": "To get a recommendation, send a POST request with a JSON body like {\"product_ids\": [1, 2]}"
}
```

## Running the Project

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd AI-Assisted-BSS
```

### 2. Create and activate a virtual environment

Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply migrations

```bash
python manage.py migrate
```

### 5. Start the development server

```bash
python manage.py runserver
```

The development server will be available at:

```text
http://127.0.0.1:8000/
```

## Testing

The project uses Django's built-in testing framework.

Run all tests for the `boxes` application:

```bash
python manage.py test boxes
```

The current test suite contains **17 tests** covering:

* Empty orders
* Cheapest valid box selection
* Weight constraints
* Volume constraints
* Product dimensions
* Product rotation
* Multiple products
* No available box
* Valid API requests
* Invalid JSON
* Empty product IDs
* Nonexistent products
* No suitable box
* API status endpoint

The latest verified test run:

```text
Found 17 test(s).
Ran 17 tests

OK
```

Detailed test output is provided separately in:

```text
TEST_OUTPUT.md
```

## Algorithm Scope

This implementation uses a deterministic rule-based/heuristic approach rather than a machine-learning model.

The system does **not** claim to solve full 3D bin-packing optimization. The implemented algorithm checks total weight, total volume, individual product dimensions, possible product rotations, and box cost.

This keeps the solution simple, explainable, and appropriate for the assignment requirements.

## AI Usage

AI tools were used during development for assistance with:

* Reviewing the box-selection logic
* Identifying limitations in the initial implementation
* Improving product rotation handling
* Designing and reviewing test cases
* Reviewing API behavior
* Debugging test failures

Details of the prompts, accepted suggestions, rejected/modified suggestions, mistakes identified, and verification process are documented in:

```text
AI_USAGE.md
```

## Verification

The implementation was verified using:

```bash
python manage.py test boxes
```

The API was also manually tested using a JSON POST request to:

```text
/api/recommend/
```

A successful request returned HTTP `200` and a recommended box.

## Limitations

The current implementation has some intentional limitations:

1. It checks whether each product can individually fit inside the selected box.
2. It uses total volume as a constraint.
3. It does not perform complete 3D spatial packing optimization for multiple products.
4. Product quantities are represented through the supplied product IDs and are not modeled as a separate order/quantity entity.

These limitations are kept explicit rather than claiming functionality that the implementation does not provide.

## License

This project was created as part of a Python/Django developer hiring assignment.
