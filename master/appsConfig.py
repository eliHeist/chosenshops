from django.urls import path, include

app_configs = [
	{ 'app_name': 'backend.deliveries', 'url': 'backend/deliveries/', 'namespace': 'deliveries' },

	{ 'app_name': 'backend.logs', 'url': 'backend/logs/', 'namespace': 'logs' },

	{ 'app_name': 'backend.orders', 'url': 'backend/orders/', 'namespace': 'orders' },

	{ 'app_name': 'backend.products', 'url': 'backend/products/', 'namespace': 'products' },

	{ 'app_name': 'app.private', 'url': 'app/private/', 'namespace': 'private' },

	{ 'app_name': 'app.public', 'url': 'app/public/', 'namespace': 'public' },

    # { "app_name": "finances.payments", "url": "finances/payments", "namespace": "payments" },
]

def getAppUrls():
    urlpatterns = []
    for config in app_configs:
        urlpatterns.append(
            path(f"{config['url']}", include(f"{config['app_name']}.urls", namespace=config['namespace']))
        )
    return urlpatterns

def getAppNames():
    return [config['app_name'] for config in app_configs]
