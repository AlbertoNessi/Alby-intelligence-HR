from pathlib import Path

from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.http import require_GET


FRONTEND_DIST_DIR = Path(settings.BASE_DIR).parent / 'frontend' / 'dist'


@require_GET
def frontend_index(request):
    index_path = FRONTEND_DIST_DIR / 'index.html'
    if not index_path.exists():
        return HttpResponse(
            'Frontend build non trovato. Esegui `cd frontend && npm run build` oppure avvia Vite con `npm run dev`.',
            status=503,
            content_type='text/plain; charset=utf-8',
        )

    return HttpResponse(index_path.read_text(encoding='utf-8'), content_type='text/html; charset=utf-8')
