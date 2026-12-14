import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .ai_services import process_audio_to_text
import logging

logger = logging.getLogger(__name__)

@csrf_exempt
def transcribe_audio_api(request):
    if request.method == 'POST':
        try:
            audio_file = request.FILES.get('audio')
            if not audio_file:
                return JsonResponse({'error': 'No audio file provided.'}, status=400)
                
            audio_bytes = audio_file.read()
            result = process_audio_to_text(audio_bytes)
            
            if 'error' in result:
                return JsonResponse({'error': result['error']}, status=500)
                
            return JsonResponse({'text': result['text']})
        except Exception as e:
            logger.error(f"Error in transcribe API: {e}")
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Invalid method. POST required.'}, status=405)
