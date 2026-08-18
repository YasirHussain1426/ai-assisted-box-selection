import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Product
from .utils import get_best_boxes_for_order

@csrf_exempt
def recommend_box_view(request):
    # --- ADD THIS BLOCK TO HANDLE BROWSER REFRESHES ---
    if request.method == 'GET':
        return JsonResponse({
            'status': 'API is active.',
            'instructions': 'To get a recommendation, send a POST request with a JSON body like {"product_ids": [1, 2]}'
        })
    # --------------------------------------------------

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            product_ids = data.get('product_ids', [])
            
            if not product_ids:
                return JsonResponse({'error': 'No product IDs provided. Please send a list of product_ids.'}, status=400)

            products = list(Product.objects.filter(id__in=product_ids))
            
            if not products:
                return JsonResponse({'error': 'No matching products found in the database.'}, status=404)

            best_box = get_best_boxes_for_order(products)
            
            if best_box:
                return JsonResponse({
                    'success': True,
                    'message': 'Box found successfully.',
                    'recommended_box': {
                        'id': best_box.id,
                        'name': best_box.name,
                        'cost': float(best_box.cost),
                        'max_weight': best_box.max_weight
                    }
                }, status=200)
            else:
                return JsonResponse({
                    'success': False,
                    'message': 'No suitable box found for the given products.'
                }, status=404)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON format.'}, status=400)

    return JsonResponse({'error': 'Method not allowed.'}, status=405)