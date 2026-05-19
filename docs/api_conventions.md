# API Directory Structure Conventions

When creating API endpoints for a Django app, create an `api` directory inside the app with the following structure:

```
app_name/
├── api/
│   ├── __init__.py
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
```

## Example Files

### serializers.py

```python
from rest_framework import serializers

from app_name.models import ModelName


class ModelNameSerializer(serializers.ModelSerializer):
    class Meta:
        model = ModelName
        fields = ['id', 'name', 'description', 'active', 'timestamp', 'updated']
        read_only_fields = ['id', 'timestamp', 'updated']
```

### views.py

```python
from rest_framework import status
from rest_framework import generics
from rest_framework.response import Response

from app_name.models import ModelName
from .serializers import ModelNameSerializer


class ModelNameCreateAPIView(generics.CreateAPIView):
    serializer_class = ModelNameSerializer

    def post(self, request, *args, **kwargs):
        serializer = ModelNameSerializer(data=request.data)

        if serializer.is_valid(raise_exception=True):
            obj = serializer.save()
            return Response({
                'success': True,
                'data': ModelNameSerializer(obj).data
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

### urls.py

```python
from django.urls import path

from .views import ModelNameCreateAPIView

app_name = 'app_name'

urlpatterns = [
    path('create/', ModelNameCreateAPIView.as_view(), name='create'),
]
```

## Including in Root URLs

Add the API urls to the root `urls.py`:

```python
re_path(r'^api/app_name/', include('app_name.api.urls', namespace='app_name_api')),
```

## JavaScript Directory Structure

Create a corresponding JS directory for frontend API calls:

```
static/js/
├── app_name/
│   └── page_name.js
```

## CSRF Token Handling

When making API calls from JavaScript, include the CSRF token in the request header. Add this code at the top of your JS file:

```javascript
//retrieve csrf token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === name + '=') {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
const csrftoken = getCookie('csrftoken');
```

Include the token in fetch requests:

```javascript
const response = await fetch('/api/app_name/create/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrftoken,
    },
    body: JSON.stringify({ name: name })
});
```

Also add `{% csrf_token %}` in the template to ensure the cookie is set:

```html
<div class="form-container">
    {% csrf_token %}
    <input type="text" id="input-field">
    <button id="submit-btn">Submit</button>
</div>
```

## Key Conventions

- Create separate `api` directory inside each app
- Use Django REST Framework classes (`generics.CreateAPIView`, `APIView`, etc.)
- Return responses with `{'success': True, 'data': ...}` format
- Use `ModelNameSerializer` naming pattern for serializers
- Use `ModelNameCreateAPIView`, `ModelNameDetailAPIView` naming pattern for views
- Set `read_only_fields` for auto-generated fields like `id`, `timestamp`, `updated`
- Always include CSRF token in POST/PUT/DELETE requests from JavaScript
- Create JS files in `static/js/app_name/` directory matching the template name
