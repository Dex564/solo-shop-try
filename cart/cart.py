from django.conf import settings
from main.models import Product

class Cart:
    def __init__(self, request):
        self.session = request.session
        self.user = request.user
        
        # Ключ корзины зависит от пользователя,  раньше было:
        # cart = self.session.get(settings.CART_SESSION_ID)

        if self.user.is_authenticated:
            cart_key = f"{settings.CART_SESSION_ID}_user_{self.user.id}"
        else:
            cart_key = f"{settings.CART_SESSION_ID}_anonymous"
        
        cart = self.session.get(cart_key)
        if not cart:
            cart = self.session[cart_key] = {}
        self.cart = cart
        self.cart_key = cart_key

    def add(self, product, quantity=1, update_quantity=False):
        product_id = str(product.id)
        
        if product_id not in self.cart:
            self.cart[product_id] = {
                'quantity': 0,
                'price': str(product.price),
                'name': product.name
            }
        
        if update_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity
        
        self.save()

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        cart = self.cart.copy()
        
        for product in products:
            cart[str(product.id)]['product'] = product
        
        for item in cart.values():
            item['total_price'] = float(item['price']) * item['quantity']
            yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        return sum(float(item['price']) * item['quantity'] for item in self.cart.values())

    def clear(self):
        del self.session[self.cart_key]
        self.save()

    def save(self):
        self.session.modified = True

    def merge_carts(self, user):
        
        anonymous_key = f"{settings.CART_SESSION_ID}_anonymous"
        user_key = f"{settings.CART_SESSION_ID}_user_{user.id}"
        
        # Получаем анонимную корзину
        anonymous_cart = self.session.get(anonymous_key, {})
        
        # Получаем пользовательскую корзину (если есть)
        user_cart = self.session.get(user_key, {})
        
        # Объединяем корзины
        for product_id, item_data in anonymous_cart.items():
            if product_id in user_cart:
                # Если товар уже есть в пользовательской корзине, суммируем количество
                user_cart[product_id]['quantity'] += item_data['quantity']
            else:
                # Если товара нет, добавляем его
                user_cart[product_id] = item_data.copy()
        
        # Сохраняем объединенную корзину
        self.session[user_key] = user_cart
        self.cart = user_cart
        self.cart_key = user_key
        
        # Удаляем анонимную корзину
        if anonymous_key in self.session:
            del self.session[anonymous_key]
        
        self.save()