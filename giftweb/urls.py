from django.urls import path
from . import views

urlpatterns = [
    #COMMON
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('login/', views.login_page, name='login'),
    path('logout/', views.logout_page, name='logout'),
    path('about/', views.about, name='about'),
    path('view-site-feedbacks/',views.view_site_feedbacks,name='view_site_feedbacks'),

    # ADMIN
    path('admin-index/', views.admin_index, name='admin_index'),
    path('admin-about/', views.admin_about, name='admin_about'),
    path('view-users/', views.view_users, name='view_users'),
    path('block-user/<int:user_id>/', views.block_user, name='block_user'),
    path('unblock-user/<int:user_id>/', views.unblock_user, name='unblock_user'),
    path('manage-categories/',views.manage_categories,name='manage_categories'),
    path('edit-category/<int:category_id>/',views.edit_category,name='edit_category'),
    path('inactive-category/<int:category_id>/',views.inactive_category,name='inactive_category'),
    path('active-category/<int:category_id>/',views.active_category,name='active_category'),
    path('manage-gifts/',views.manage_gifts,name='manage_gifts'),       
    path('view-gifts/',views.view_gifts,name='view_gifts'),
    path('edit-gift/<int:gift_id>/',views.edit_gift,name='edit_gift'),
    path('delete-gift/<int:gift_id>/',views.delete_gift,name='delete_gift'),
    path('delete-gift-image/<int:image_id>/',views.delete_gift_image,name='delete_gift_image'),
    path('admin-view-orders/',views.admin_view_orders,name='admin_view_orders'),
    path('admin-order-details/<int:order_id>/',views.admin_order_details,name='admin_order_details'),
    path('admin-view-reviews/',views.admin_view_reviews,name='admin_view_reviews'),
    path('admin-reply-review/<int:review_id>/',views.admin_reply_review,name='admin_reply_review'),
    path('admin-view-site-feedbacks/',views.admin_view_site_feedbacks,name='admin_view_site_feedbacks'),
    path('admin-reply-site-feedback/<int:feedback_id>/',views.admin_reply_site_feedback,name='admin_reply_site_feedback'),
    path('delete-site-feedback/<int:feedback_id>/',views.delete_site_feedback,name='delete_site_feedback'),
    path('admin-notifications/',views.admin_notifications,name='admin_notifications'),
    path('mark-notification-read/<int:notification_id>/',views.mark_notification_read,name='mark_notification_read'),
    path('mark-all-notifications-read/',views.mark_all_notifications_read,name='mark_all_notifications_read'),
   


    # USER  
    path('user-index/', views.user_index, name='user_index'),
    path('ai-gift-recommendation/', views.ai_gift_recommendation, name='ai_gift_recommendation'),
    path('user-about/', views.user_about, name='user_about'),
    path('view-profile/', views.view_profile, name='view_profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('view-categories/', views.view_categories, name='view_categories'),
    path('category-products/<int:category_id>/',views.category_products,name='category_products'),
    path('product-details/<int:gift_id>/',views.product_details,name='product_details'),
    path('add-wishlist/<int:gift_id>/',views.add_wishlist,name='add_wishlist'),
    path('remove-wishlist/<int:gift_id>/',views.remove_wishlist,name='remove_wishlist'),
    path('view-wishlist/',views.view_wishlist,name='view_wishlist'),
    path('add-to-cart/<int:gift_id>/',views.add_to_cart,name='add_to_cart'),
    path('view-cart/',views.view_cart,name='view_cart'),
    path('update-cart/<int:cart_id>/<str:action>/',views.update_cart_quantity,name='update_cart_quantity'),
    path('remove-cart/<int:cart_id>/',views.remove_cart_item,name='remove_cart_item'),
    path('checkout/',views.checkout,name='checkout'),
    path('buy-now/<int:gift_id>/',views.buy_now,name='buy_now'),
    path('direct-checkout/<int:gift_id>/',views.direct_checkout,name='direct_checkout'),
    path('my-orders/',views.my_orders,name='my_orders'),
    path('order-details/<int:order_id>/',views.order_details,name='order_details'),
    path('cancel-order/<int:order_id>/',views.cancel_order,name='cancel_order'),
    path('add_product_review/<int:gift_id>/',views.add_product_review,name='add_product_review'),
    path('add-site-feedback/',views.add_site_feedback,name='add_site_feedback'),
    path('my-site-feedbacks/',views.my_site_feedbacks,name='my_site_feedbacks'),
    path('add-reminder/',views.add_reminder,name='add_reminder'),
    path('my-reminders/',views.my_reminders,name='my_reminders'),
    path('delete-reminder/<int:reminder_id>/',views.delete_reminder,name='delete_reminder'),
    path('edit-reminder/<int:reminder_id>/',views.edit_reminder,name='edit_reminder'),
    path('my-notifications/',views.my_notifications,name='my_notifications'),
    path('mark-notification-read/<int:notification_id>/',views.mark_notification_read,name='mark_notification_read'),
    path('mark-all-read/',views.mark_all_read,name='mark_all_read'),
   



    #test mail url and test using: http://127.0.0.1:8000/test-mail/
    path('test-mail/', views.test_mail, name='test_mail'),

]