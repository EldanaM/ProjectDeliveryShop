from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from django.core.mail import send_mail

from .models import Order
from .serializers import OrderSerializer

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    @action(detail=True, methods=['post'], url_path='set-status')
    def set_status(self,request,pk=None):  
        order=self.get_object()
        new_status = request.data.get('status')

        if new_status not in dict (Order.STATUS_CHOICES).keys():
            return Response({'error':'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
        
        old_status = order.status
        order.status = new_status
        order.save()

        if old_status != new_status:
            if new_status == 'cancelled':
                message_text = f'Здравствуйте, {order.customer_name}!\nК сожалению, ваш заказ "{order.product_name}" был отменен.'
            elif new_status == 'delivered':
                message_text = f'Здравствуйте, {order.customer_name}!\nВаш заказ "{order.product_name}" доставлен! Спасибо за покупку!'
            elif new_status == 'shipped':
                message_text = f'Здравствуйте, {order.customer_name}!\nВаш заказ "{order.product_name}" отправлен и скоро прибудет к вам.'
            else:
                message_text = f'Здравствуйте, {order.customer_name}!\nСтатус вашего заказа "{order.product_name}" изменен на: {order.get_status_display()}'
            
            send_mail(
                subject=f'Обновление статуса заказа: {order.product_name}',
                message=message_text,
                from_email='shop@example.com',
                recipient_list=[order.customer_email],
                fail_silently=False
            )
        
        serializer = self.get_serializer(order)
        return Response(serializer.data)