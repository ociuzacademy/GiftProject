from giftweb.ai_utils import recommend_gifts
from giftweb.models import ReminderNotification
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.core.files.storage import FileSystemStorage
from .models import *
from datetime import datetime
from django.db.models import Q
import re
import uuid
from datetime import timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

# Create your views here.

#INDEX PAGE

def index(request):

    feedbacks = SiteFeedback.objects.all().order_by(
        '-created_at'
    )[:6]

    feedback_count = feedbacks.count()

    average_rating = 0

    if feedback_count > 0:

        total_rating = 0

        for feedback in feedbacks:

            total_rating += feedback.rating

        average_rating = round(
            total_rating / feedback_count,
            1
        )

    context = {

        'feedbacks': feedbacks,

        'feedback_count': feedback_count,

        'average_rating': average_rating
    }

    return render(
        request,
        'index.html',
        context
    )

#REGISTER PAGE

def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        address = request.POST.get('address')
        profile_image = request.FILES.get('profile_image')
        # EMAIL EXISTS
        if UserRegister.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists')
            return redirect('register')
        # PHONE VALIDATION
        if not phone.isdigit():
            messages.error(request, 'Phone number must contain only digits')
            return redirect('register')
        if len(phone) != 10:
            messages.error(request, 'Phone number must be exactly 10 digits')
            return redirect('register')
        # PASSWORD MATCH
        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return redirect('register')
        # PASSWORD LENGTH
        if len(password) < 8:
            messages.error(request, 'Password must contain at least 8 characters')
            return redirect('register')
        # PASSWORD UPPERCASE
        if not re.search(r'[A-Z]', password):
            messages.error(request, 'Password must contain at least one uppercase letter')
            return redirect('register')
        # PASSWORD LOWERCASE
        if not re.search(r'[a-z]', password):
            messages.error(request, 'Password must contain at least one lowercase letter')
            return redirect('register')
        # PASSWORD NUMBER
        if not re.search(r'[0-9]', password):
            messages.error(request, 'Password must contain at least one number')
            return redirect('register')
        # PASSWORD SPECIAL CHARACTER
        if not re.search(r'[@$!%*?&]', password):
            messages.error(request, 'Password must contain at least one special character')
            return redirect('register')
        # SAVE USER
        UserRegister.objects.create(
            name=name,
            email=email,
            phone=phone,
            password=password,
            address=address,
            profile_image=profile_image
        )
        messages.success(request, 'Registration Successful')
        return redirect('login')
        
    return render(request, 'register.html')

#LOGIN PAGE

def login_page(request):

    if request.method == 'POST':

        email = request.POST.get('email')
        password = request.POST.get('password')

        # ADMIN LOGIN

        admin = Tbl_Admin.objects.filter(email=email).first()

        if admin:

            if admin.password == password:

                request.session['admin_id'] = admin.id
                request.session['admin_name'] = admin.username
                request.session['role'] = admin.role

                messages.success(request, 'Admin Login Successful')

                return redirect('admin_index')

        # USER LOGIN

        user = UserRegister.objects.filter(email=email).first()

        if user:

            # PASSWORD CHECK (CASE SENSITIVE)

            if user.password != password:

                messages.error(request, 'Invalid Password')
                return redirect('login')

            # BLOCK CHECK

            if user.status == 'BLOCKED':

                messages.error(request, 'Your account has been blocked')
                return redirect('login')

            request.session['user_id'] = user.id
            request.session['user_name'] = user.name
            request.session['role'] = user.role

            messages.success(request, 'User Login Successful')

            return redirect('user_index')

        messages.error(request, 'Invalid Email')

        return redirect('login')

    return render(request, 'login.html')

# LOGOUT

def logout_page(request):

    request.session.flush()

    return redirect('login')


# ABOUT

def about(request):
    return render(request, 'about.html')

    
# VIEW SITE FEEDBACKS

def view_site_feedbacks(request):

    feedbacks = SiteFeedback.objects.all().order_by(
        '-created_at'
    )

    context = {
        'feedbacks': feedbacks
    }

    return render(
        request,
        'view_site_feedbacks.html',
        context
    )


# ADMIN INDEX

def admin_index(request):

    if request.session.get('role') != 'admin':
        return redirect('login')

    return render(request, 'admin/admin_index.html')

#ADMIN ABOUT

def admin_about(request):
    return render(request, 'admin/admin_about.html')


# VIEW USERS

def view_users(request):

    if request.session.get('role') != 'admin':
        return redirect('login')

    users = UserRegister.objects.all().order_by('-id')

    context = {
        'users': users
    }

    return render(request, 'admin/view_users.html', context)


# BLOCK USER

def block_user(request, user_id):

    if request.session.get('role') != 'admin':
        return redirect('login')

    user = UserRegister.objects.get(id=user_id)

    user.status = 'BLOCKED'

    user.save()

    messages.success(request, 'User Blocked Successfully')

    return redirect('view_users')


# UNBLOCK USER

def unblock_user(request, user_id):

    if request.session.get('role') != 'admin':
        return redirect('login')

    user = UserRegister.objects.get(id=user_id)

    user.status = 'ACTIVE'

    user.save()

    messages.success(request, 'User Unblocked Successfully')

    return redirect('view_users')


# MANAGE CATEGORY
def manage_categories(request):

    if request.session.get('role') != 'admin':
        return redirect('login')

    # ADD CATEGORY

    if request.method == 'POST':

        category_name = request.POST.get('category_name')
        description = request.POST.get('description')
        category_image = request.FILES.get('category_image')

        if GiftCategory.objects.filter(
            category_name=category_name
        ).exists():

            messages.error(request, 'Category already exists')

            return redirect('manage_categories')

        GiftCategory.objects.create(
            category_name=category_name,
            description=description,
            category_image=category_image
        )

        messages.success(request, 'Category Added Successfully')

        return redirect('manage_categories')

    # SEARCH

    search = request.GET.get('search')

    categories = GiftCategory.objects.all().order_by('-id')

    if search:

        categories = categories.filter(
            category_name__icontains=search
        )

    # PAGINATION

    paginator = Paginator(categories, 5)

    page_number = request.GET.get('page')

    categories = paginator.get_page(page_number)

    context = {
        'categories': categories,
        'search': search
    }

    return render(request,
                  'admin/manage_categories.html',
                  context)

#EDIT CATEGORY

def edit_category(request, category_id):

    if request.session.get('role') != 'admin':
        return redirect('login')

    category = GiftCategory.objects.get(id=category_id)

    if request.method == 'POST':

        category.category_name = request.POST.get('category_name')

        category.description = request.POST.get('description')

        if request.FILES.get('category_image'):

            category.category_image = request.FILES.get(
                'category_image'
            )

        category.save()

        messages.success(request,
                         'Category Updated Successfully')

        return redirect('manage_categories')

    context = {
        'category': category
    }

    return render(request,
                  'admin/edit_category.html',
                  context)


# BLOCK CATEGORY

def inactive_category(request, category_id):

    if request.session.get('role') != 'admin':
        return redirect('login')

    category = GiftCategory.objects.get(id=category_id)

    category.status = 'INACTIVE'

    category.save()

    messages.success(request, 'Category Inactivated')

    return redirect('manage_categories')


# ACTIVATE CATEGORY

def active_category(request, category_id):

    if request.session.get('role') != 'admin':
        return redirect('login')

    category = GiftCategory.objects.get(id=category_id)

    category.status = 'ACTIVE'

    category.save()

    messages.success(request, 'Category Activated')

    return redirect('manage_categories')

# MANAGE GIFT

# MANAGE GIFT

def manage_gifts(request):

    if request.session.get('role') != 'admin':

        return redirect('login')

    categories = GiftCategory.objects.filter(
        status='ACTIVE'
    )

    if request.method == 'POST':

        category_id = request.POST.get(
            'category'
        )

        gift_name = request.POST.get(
            'gift_name'
        )

        description = request.POST.get(
            'description'
        )

        price = request.POST.get(
            'price'
        )

        stock = request.POST.get(
            'stock'
        )

        delivery_date = request.POST.get(
            'delivery_date'
        )

        is_personalized = request.POST.get(
            'is_personalized'
        )

        category = GiftCategory.objects.get(
            id=category_id
        )

        # CREATE GIFT

        gift = Gift.objects.create(

            category=category,

            gift_name=gift_name,

            description=description,

            price=price,

            stock=stock,

            delivery_date=delivery_date,

            is_personalized=True if is_personalized else False
        )

        # MULTIPLE IMAGES

        images = request.FILES.getlist(
            'gift_images'
        )

        for image in images:

            GiftImage.objects.create(

                gift=gift,

                image=image
            )

        messages.success(
            request,
            'Gift Added Successfully'
        )

        return redirect('manage_gifts')

    context = {
        'categories': categories
    }

    return render(
        request,
        'admin/manage_gifts.html',
        context
    )

# VIEW GIFTS

def view_gifts(request):

    if request.session.get('role') != 'admin':
        return redirect('login')

    search = request.GET.get('search')

    gifts = Gift.objects.all().order_by('-id')

    # SEARCH

    if search:

        gifts = gifts.filter(
            Q(gift_name__icontains=search) |
            Q(category__category_name__icontains=search)
        )

    # PAGINATION

    paginator = Paginator(gifts, 5)

    page_number = request.GET.get('page')

    gifts = paginator.get_page(page_number)

    context = {
        'gifts': gifts,
        'search': search
    }

    return render(request,
                  'admin/view_gifts.html',
                  context)

# EDIT GIFT

# EDIT GIFT

def edit_gift(request, gift_id):

    if request.session.get('role') != 'admin':

        return redirect('login')

    gift = Gift.objects.get(
        id=gift_id
    )

    categories = GiftCategory.objects.filter(
        status='ACTIVE'
    )

    if request.method == 'POST':

        category_id = request.POST.get(
            'category'
        )

        gift.category = GiftCategory.objects.get(
            id=category_id
        )

        gift.gift_name = request.POST.get(
            'gift_name'
        )

        gift.description = request.POST.get(
            'description'
        )

        gift.price = request.POST.get(
            'price'
        )

        gift.stock = request.POST.get(
            'stock'
        )

        gift.delivery_date = request.POST.get(
            'delivery_date'
        )

        gift.is_personalized = True if request.POST.get(
            'is_personalized'
        ) else False

        gift.save()

        # NEW IMAGES

        images = request.FILES.getlist(
            'gift_images'
        )

        for image in images:

            GiftImage.objects.create(

                gift=gift,

                image=image
            )

        messages.success(
            request,
            'Gift Updated Successfully'
        )

        return redirect('view_gifts')

    context = {

        'gift': gift,

        'categories': categories
    }

    return render(
        request,
        'admin/edit_gift.html',
        context
    )

# DELETE GIFT IMAGE

def delete_gift_image(request, image_id):

    if request.session.get('role') != 'admin':
        return redirect('login')

    image = GiftImage.objects.get(id=image_id)

    gift_id = image.gift.id

    image.delete()

    messages.success(request,
                     'Image Deleted Successfully')

    return redirect('edit_gift', gift_id=gift_id)


# DELETE GIFT

def delete_gift(request, gift_id):

    if request.session.get('role') != 'admin':
        return redirect('login')

    gift = Gift.objects.get(id=gift_id)

    gift.delete()

    messages.success(request,
                     'Gift Deleted Successfully')

    return redirect('view_gifts')

# ADMIN VIEW ORDERS

def admin_view_orders(request):

    if 'admin_id' not in request.session:

        return redirect('login')

    orders = Order.objects.all().order_by(
        '-created_at'
    )

    context = {
        'orders': orders
    }

    return render(
        request,
        'admin/view_orders.html',
        context
    )

    
    
# ADMIN ORDER DETAILS

def admin_order_details(request, order_id):

    if 'admin_id' not in request.session:

        return redirect('login')

    order = Order.objects.get(
        id=order_id
    )

    order_items = OrderItem.objects.filter(
        order=order
    )

    payment = Payment.objects.filter(
        order=order
    ).first()

    # STATUS UPDATE

    if request.method == 'POST':

        new_status = request.POST.get(
            'order_status'
        )

        order.order_status = new_status

        # COD PAYMENT SUCCESS
        # ONLY WHEN ORDER DELIVERED

        if (
            payment.payment_method == 'COD'
            and
            new_status == 'DELIVERED'
        ):

            payment.payment_status = 'SUCCESS'

            payment.save()

        # ONLINE PAYMENT REFUND

        if new_status == 'REFUNDED':

            payment.payment_status = 'SUCCESS'

            payment.save()

            Notification.objects.create(

                title='Refund Completed',

                message=f'''
                Refund Completed Successfully.
                Order ID:
                {order.order_id}
                '''
            )

        order.save()

        messages.success(
            request,
            'Order Status Updated Successfully'
        )

        return redirect(
            'admin_order_details',
            order_id=order.id
        )

    context = {

        'order': order,

        'order_items': order_items,

        'payment': payment
    }

    return render(
        request,
        'admin/order_details.html',
        context
    )

# ADMIN VIEW REVIEWS

def admin_view_reviews(request):

    if 'admin_id' not in request.session:

        return redirect('login')

    reviews = ProductReview.objects.all().order_by(
        '-created_at'
    )

    context = {
        'reviews': reviews
    }

    return render(
        request,
        'admin/view_reviews.html',
        context
    )


# ADMIN REPLY REVIEW

def admin_reply_review(request, review_id):

    if 'admin_id' not in request.session:

        return redirect('login')

    review = ProductReview.objects.get(
        id=review_id
    )

    if request.method == 'POST':

        admin_reply = request.POST.get(
            'admin_reply'
        )

        review.admin_reply = admin_reply

        review.save()

        messages.success(
            request,
            'Reply Added Successfully'
        )

        return redirect(
            'admin_view_reviews'
        )

    context = {
        'review': review
    }

    return render(
        request,
        'admin/reply_review.html',
        context
    )

# ADMIN VIEW SITE FEEDBACKS

def admin_view_site_feedbacks(request):

    if 'admin_id' not in request.session:

        return redirect('login')

    feedbacks = SiteFeedback.objects.all().order_by(
        '-created_at'
    )

    context = {
        'feedbacks': feedbacks
    }

    return render(
        request,
        'admin/view_site_feedbacks.html',
        context
    )

# ADMIN REPLY SITE FEEDBACK

def admin_reply_site_feedback(request,
                              feedback_id):

    if 'admin_id' not in request.session:

        return redirect('login')

    feedback = SiteFeedback.objects.get(
        id=feedback_id
    )

    if request.method == 'POST':

        admin_reply = request.POST.get(
            'admin_reply'
        )

        feedback.admin_reply = admin_reply

        feedback.save()

        messages.success(
            request,
            'Reply Added Successfully'
        )

        return redirect(
            'admin_view_site_feedbacks'
        )

    context = {
        'feedback': feedback
    }

    return render(
        request,
        'admin/reply_site_feedback.html',
        context
    )

# DELETE SITE FEEDBACK

def delete_site_feedback(request,
                         feedback_id):

    if 'admin_id' not in request.session:

        return redirect('login')

    feedback = SiteFeedback.objects.get(
        id=feedback_id
    )

    feedback.delete()

    messages.success(
        request,
        'Feedback Deleted Successfully'
    )

    return redirect(
        'admin_view_site_feedbacks'
    )

# VIEW NOTIFICATIONS

def admin_notifications(request):

    if 'admin_id' not in request.session:

        return redirect('login')

    notifications = Notification.objects.all().order_by(
        'is_read',
        '-created_at'
    )

    unread_count = Notification.objects.filter(
        is_read=False
    ).count()

    context = {

        'notifications': notifications,

        'unread_count': unread_count
    }

    return render(
        request,
        'admin/notifications.html',
        context
    )

# MARK AS READ

def mark_notification_read(request,
                           notification_id):

    if 'admin_id' not in request.session:

        return redirect('login')

    notification = Notification.objects.get(
        id=notification_id
    )

    notification.is_read = True

    notification.save()

    return redirect(
        'admin_notifications'
    )

# MARK ALL READ

def mark_all_notifications_read(request):

    if 'admin_id' not in request.session:

        return redirect('login')

    Notification.objects.filter(
        is_read=False
    ).update(
        is_read=True
    )

    messages.success(
        request,
        'All Notifications Marked As Read'
    )

    return redirect(
        'admin_notifications'
    )





# USER INDEX

def user_index(request):

    if request.session.get('role') != 'user':

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    today = timezone.now().date()

    reminders = OccasionReminder.objects.filter(
        user=user
    )

    for reminder in reminders:

        reminder_date = (

            reminder.event_date -

            timedelta(
                days=reminder.reminder_days_before
            )
        )

        # CHECK REMINDER DATE

        if reminder_date == today:

            # AVOID DUPLICATE NOTIFICATIONS

            already_exists = ReminderNotification.objects.filter(

                user=user,

                title='Occasion Reminder',

                message__icontains=reminder.person_name

            ).exists()

            if not already_exists:

                # CREATE NOTIFICATION

                ReminderNotification.objects.create(

                    user=user,

                    title='Occasion Reminder',

                    message=f'''
                    {reminder.person_name}'s
                    {reminder.occasion_type}
                    is coming in
                    {reminder.reminder_days_before}
                    days 🎉
                    '''
                )

                # DEBUG

                print("EMAIL STARTING...")

                # SEND EMAIL

                send_mail(

                    'Upcoming Occasion Reminder',

                    f'''
                    Hello {user.name},

                    Reminder 🎉

                    {reminder.person_name}'s
                    {reminder.occasion_type}
                    is coming soon.

                    Event Date:
                    {reminder.event_date}

                    Visit GIFTIFY and
                    surprise your loved ones
                    with beautiful gifts.

                    Thank You,
                    GIFTIFY Team
                    ''',

                    settings.EMAIL_HOST_USER,

                    [user.email],

                    fail_silently=False
                )

                print("EMAIL SENT SUCCESSFULLY")

    # USER NOTIFICATIONS

    notifications = ReminderNotification.objects.filter(
        user=user
    ).order_by('-created_at')[:5]

    reminder_unread_count = ReminderNotification.objects.filter(
        user=user,
        is_read=False
    ).count()

    context = {

        'notifications': notifications,

        'reminder_unread_count': reminder_unread_count
    }

    return render(
        request,
        'user/user_index.html',
        context
    )

#USER ABOUT

def user_about(request):
    return render(request, 'user/user_about.html')

# AI PERSONALIZED GIFT RECOMMENDATION

def ai_gift_recommendation(request):

    if 'user_id' not in request.session:
        return redirect('login')

    if request.method == 'POST':

        recipient = request.POST.get('recipient', '').strip()
        age = request.POST.get('age', '').strip()
        gender = request.POST.get('gender', '').strip()
        occasion = request.POST.get('occasion', '').strip()
        budget = request.POST.get('budget', '').strip()
        interests = request.POST.get('interests', '').strip()
        personality = request.POST.get('personality', '').strip()

        # BASIC VALIDATION

        if not all([
            recipient,
            age,
            gender,
            occasion,
            budget,
            interests,
            personality
        ]):
            messages.error(
                request,
                'Please fill all fields.'
            )
            return redirect('ai_gift_recommendation')

        try:
            age = int(age)
            budget = float(budget)

            if age <= 0:
                raise ValueError

            if budget <= 0:
                raise ValueError

        except ValueError:

            messages.error(
                request,
                'Please enter a valid age and budget.'
            )

            return redirect('ai_gift_recommendation')

        # GET ONLY PRODUCTS THAT CAN ACTUALLY BE PURCHASED

        available_gifts = Gift.objects.filter(
            status='ACTIVE',
            stock__gt=0,
            price__lte=budget
        ).select_related('category')

        if not available_gifts.exists():

            messages.error(
                request,
                'No gifts are available within this budget.'
            )

            return redirect('ai_gift_recommendation')

        try:

            ai_results = recommend_gifts(
                recipient=recipient,
                age=age,
                gender=gender,
                occasion=occasion,
                budget=budget,
                interests=interests,
                personality=personality,
                gifts=available_gifts
            )

        except Exception as error:

            print("AI Recommendation Error:", error)

            messages.error(
                request,
                'Unable to generate recommendations right now.'
            )

            return redirect('ai_gift_recommendation')

        # CONVERT AI GIFT IDS TO REAL DATABASE OBJECTS

        recommendations = []

        gift_map = {
            gift.id: gift
            for gift in available_gifts
        }

        for result in ai_results:

            try:
                gift_id = int(result.get('gift_id'))
            except (TypeError, ValueError):
                continue

            gift = gift_map.get(gift_id)

            if not gift:
                continue

            recommendations.append({
                'gift': gift,
                'reason': result.get(
                    'reason',
                    'Recommended based on your preferences.'
                )
            })

        if not recommendations:

            messages.error(
                request,
                'No suitable recommendations were found.'
            )

            return redirect('ai_gift_recommendation')

        context = {
            'recommendations': recommendations,

            'recipient': recipient,
            'age': age,
            'gender': gender,
            'occasion': occasion,
            'budget': budget,
            'interests': interests,
            'personality': personality
        }

        return render(
            request,
            'user/ai_gift_results.html',
            context
        )

    return render(
        request,
        'user/ai_gift_recommendation.html'
    )

#MY PROFILE

def view_profile(request):

    if 'user_id' not in request.session:
        return redirect('login')

    user = UserRegister.objects.get(id=request.session['user_id'])

    context = {
        'user': user
    }

    return render(request, 'user/view_profile.html', context)

#EDIT PROFILE

def edit_profile(request):

    if 'user_id' not in request.session:
        return redirect('login')

    user = UserRegister.objects.get(id=request.session['user_id'])

    if request.method == 'POST':

        user.name = request.POST.get('name')
        user.email = request.POST.get('email')
        user.phone = request.POST.get('phone')
        user.address = request.POST.get('address')

        # IMAGE UPDATE

        if request.FILES.get('profile_image'):
            user.profile_image = request.FILES.get('profile_image')

        user.save()

        messages.success(request, 'Profile Updated Successfully')

        return redirect('view_profile')

    context = {
        'user': user
    }

    return render(request, 'user/edit_profile.html', context)

#CHANGE PASSWORD

def change_password(request):

    if 'user_id' not in request.session:
        return redirect('login')

    user = UserRegister.objects.get(id=request.session['user_id'])

    if request.method == 'POST':

        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        # OLD PASSWORD CHECK

        if user.password != old_password:

            messages.error(request, 'Old Password is Incorrect')
            return redirect('change_password')

        # PASSWORD MATCH

        if new_password != confirm_password:

            messages.error(request, 'New Password and Confirm Password do not match')
            return redirect('change_password')

        # PASSWORD LENGTH

        if len(new_password) < 8:

            messages.error(request, 'Password must contain at least 8 characters')
            return redirect('change_password')

        # UPPERCASE

        if not re.search(r'[A-Z]', new_password):

            messages.error(request, 'Password must contain at least one uppercase letter')
            return redirect('change_password')

        # LOWERCASE

        if not re.search(r'[a-z]', new_password):

            messages.error(request, 'Password must contain at least one lowercase letter')
            return redirect('change_password')

        # NUMBER

        if not re.search(r'[0-9]', new_password):

            messages.error(request, 'Password must contain at least one number')
            return redirect('change_password')

        # SPECIAL CHARACTER

        if not re.search(r'[@$!%*?&]', new_password):

            messages.error(request, 'Password must contain at least one special character')
            return redirect('change_password')

        # SAVE PASSWORD

        user.password = new_password
        user.save()

        messages.success(request, 'Password Changed Successfully')

        return redirect('view_profile')

    return render(request, 'user/change_password.html')

# USER VIEW CATEGORIES

def view_categories(request):

    search = request.GET.get('search')

    categories = GiftCategory.objects.filter(
        status='ACTIVE'
    ).order_by('-id')

    if search:

        categories = categories.filter(
            category_name__icontains=search
        )

    context = {

        'categories': categories,
        'search': search

    }

    return render(
        request,
        'user/view_categories.html',
        context
    )

# CATEGORY PRODUCTS

def category_products(request, category_id):

    category = GiftCategory.objects.get(
        id=category_id,
        status='ACTIVE'
    )

    search = request.GET.get('search')

    gifts = Gift.objects.filter(
        category=category,
        status='ACTIVE'
    ).order_by('-id')

    if search:
        gifts = gifts.filter(
            gift_name__icontains=search
        )
    
    wishlist_gift_ids = []

    if 'user_id' in request.session:
        user = UserRegister.objects.get(
            id=request.session['user_id']
        )
        wishlist_gift_ids = list(          # ← convert to list
            Wishlist.objects.filter(
                user=user
            ).values_list('gift_id', flat=True)
        )

    paginator = Paginator(gifts, 8)
    page_number = request.GET.get('page')
    gifts = paginator.get_page(page_number)

    context = {
        'category': category,
        'gifts': gifts,
        'search': search,
        'wishlist_gift_ids': wishlist_gift_ids   # ← ADD THIS
    }

    return render(request,
                  'user/category_products.html',
                  context)

# PRODUCT DETAILS

def product_details(request, gift_id):

    gift = Gift.objects.get(
        id=gift_id,
        status='ACTIVE'
    )

    related_products = Gift.objects.filter(
        category=gift.category,
        status='ACTIVE'
    ).exclude(id=gift.id)[:4]

    # DEFAULT

    is_wishlisted = False

    # REVIEWS

    reviews = ProductReview.objects.filter(
        gift=gift
    ).order_by('-created_at')

    review_count = reviews.count()

    average_rating = 0

    if review_count > 0:

        total_rating = 0

        for review in reviews:

            total_rating += review.rating

        average_rating = round(
            total_rating / review_count,
            1
        )

    # WISHLIST

    if 'user_id' in request.session:

        user = UserRegister.objects.get(
            id=request.session['user_id']
        )

        is_wishlisted = Wishlist.objects.filter(
            user=user,
            gift=gift
        ).exists()

    context = {

        'gift': gift,

        'related_products': related_products,

        'is_wishlisted': is_wishlisted,

        'reviews': reviews,

        'review_count': review_count,

        'average_rating': average_rating
    }

    return render(
        request,
        'user/product_details.html',
        context
    )

# ADD TO WISHLIST

def add_wishlist(request, gift_id):

    if 'user_id' not in request.session:
        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    gift = Gift.objects.get(id=gift_id)

    Wishlist.objects.get_or_create(
        user=user,
        gift=gift
    )

    messages.success(request,
                     'Added To Wishlist')

    return redirect(request.META.get('HTTP_REFERER'))


# REMOVE WISHLIST

def remove_wishlist(request, gift_id):

    if 'user_id' not in request.session:
        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    Wishlist.objects.filter(
        user=user,
        gift_id=gift_id
    ).delete()

    messages.success(request,
                     'Removed From Wishlist')

    return redirect(request.META.get('HTTP_REFERER'))

# VIEW WISHLIST

def view_wishlist(request):

    if 'user_id' not in request.session:
        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    wishlist_items = Wishlist.objects.filter(
        user=user
    ).select_related('gift')

    context = {
        'wishlist_items': wishlist_items
    }

    return render(request,
                  'user/view_wishlist.html',
                  context)

# ADD TO CART

def add_to_cart(request, gift_id):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    gift = Gift.objects.get(id=gift_id)

    cart_item, created = Cart.objects.get_or_create(
        user=user,
        gift=gift
    )

    # IF ALREADY EXISTS

    if not created:

        if cart_item.quantity < gift.stock:

            cart_item.quantity += 1
            cart_item.save()

    messages.success(request,
                     'Product Added To Cart')

    return redirect('view_cart')


# VIEW CART

def view_cart(request):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    cart_items = Cart.objects.filter(
        user=user
    )

    total = 0

    # SUBTOTAL CALCULATION

    for item in cart_items:

        item.subtotal = item.gift.price * item.quantity

        total += item.subtotal

    context = {
        'cart_items': cart_items,
        'total': total
    }

    return render(request,
                  'user/view_cart.html',
                  context)

# UPDATE CART QUANTITY

def update_cart_quantity(request,
                         cart_id,
                         action):

    cart_item = Cart.objects.get(id=cart_id)

    # INCREASE

    if action == 'increase':

        if cart_item.quantity < cart_item.gift.stock:

            cart_item.quantity += 1

    # DECREASE

    elif action == 'decrease':

        if cart_item.quantity > 1:

            cart_item.quantity -= 1

    cart_item.save()

    return redirect('view_cart')


# REMOVE CART PRODUCT

def remove_cart_item(request, cart_id):

    cart_item = Cart.objects.get(id=cart_id)

    cart_item.delete()

    messages.success(request,
                     'Product Removed From Cart')

    return redirect('view_cart')

# CHECKOUT PAGE + PLACE ORDER

def checkout(request):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    cart_items = Cart.objects.filter(
        user=user
    )

    # EMPTY CART

    if not cart_items.exists():

        messages.error(
            request,
            'Cart Is Empty'
        )

        return redirect('view_cart')

    total = 0

    # SUBTOTAL

    for item in cart_items:

        item.subtotal = (
            item.gift.price * item.quantity
        )

        total += item.subtotal

    # PLACE ORDER

    if request.method == 'POST':

        full_name = request.POST.get(
            'full_name'
        )

        phone = request.POST.get(
            'phone'
        )

        place = request.POST.get(
            'place'
        )

        address = request.POST.get(
            'address'
        )

        payment_method = request.POST.get(
            'payment_method'
        )

        # PHONE VALIDATION

        if not phone.isdigit():

            messages.error(
                request,
                'Phone Must Contain Digits'
            )

            return redirect('checkout')

        if len(phone) != 10:

            messages.error(
                request,
                'Phone Must Be 10 Digits'
            )

            return redirect('checkout')

        # STOCK CHECK

        for item in cart_items:

            if item.quantity > item.gift.stock:

                messages.error(
                    request,
                    f'{item.gift.gift_name} Out Of Stock'
                )

                return redirect('view_cart')

        # CREATE ORDER ID

        order_id = 'ORD-' + str(
            uuid.uuid4().hex[:10].upper()
        )

        # CREATE ORDER

        order = Order.objects.create(

            user=user,

            order_id=order_id,

            full_name=full_name,

            phone=phone,

            address=address,

            place=place,

            total_amount=total,

            payment_method=payment_method
        )

        # CREATE ORDER ITEMS

        for item in cart_items:

            subtotal = (
                item.gift.price * item.quantity
            )

            OrderItem.objects.create(

                order=order,

                gift=item.gift,

                quantity=item.quantity,

                price=item.gift.price,

                subtotal=subtotal
            )

            # REDUCE STOCK

            item.gift.stock -= item.quantity

            item.gift.save()

            # LOW STOCK

            if item.gift.stock < 5:

                Notification.objects.create(

                    title='Low Stock Alert',

                    message=f'''
                    {item.gift.gift_name}
                    stock is running low.
                    Only {item.gift.stock}
                    remaining.
                    '''
                )

            # OUT OF STOCK

            if item.gift.stock == 0:

                Notification.objects.create(

                    title='Out Of Stock',

                    message=f'''
                    {item.gift.gift_name}
                    is now out of stock.
                    '''
                )

        # PAYMENT VARIABLES

        payment_status = 'SUCCESS'

        upi_id = None

        card_holder_name = None

        card_last_4_digits = None

        expiry_date = None

        cvv = None

        # COD

        if payment_method == 'COD':

            payment_status = 'PENDING'

        # UPI

        elif payment_method == 'UPI':

            upi_id = request.POST.get(
                'upi_id'
            )

            # UPI VALIDATION

            if not upi_id:

                messages.error(
                    request,
                    'Enter UPI ID'
                )

                return redirect('checkout')

        # CARD

        elif payment_method == 'CARD':

            card_holder_name = request.POST.get(
                'card_holder_name'
            )

            card_number = request.POST.get(
                'card_number'
            )

            expiry_date = request.POST.get(
                'expiry_date'
            )

            cvv = request.POST.get(
                'cvv'
            )

            # CARD HOLDER

            if not card_holder_name:

                messages.error(
                    request,
                    'Enter Card Holder Name'
                )

                return redirect('checkout')

            # CARD NUMBER

            if not card_number.isdigit():

                messages.error(
                    request,
                    'Invalid Card Number'
                )

                return redirect('checkout')

            if len(card_number) != 16:

                messages.error(
                    request,
                    'Card Must Be 16 Digits'
                )

                return redirect('checkout')

            # LAST 4 DIGITS

            card_last_4_digits = (
                card_number[-4:]
            )

            # CVV VALIDATION

            if len(cvv) != 3 or not cvv.isdigit():

                messages.error(
                    request,
                    'Invalid CVV'
                )

                return redirect('checkout')

            # EXPIRY VALIDATION

            try:

                expiry_month, expiry_year = (
                    expiry_date.split('/')
                )

                expiry_month = int(
                    expiry_month
                )

                expiry_year = int(
                    expiry_year
                )

                # CURRENT DATE

                current_date = datetime.now()

                current_month = (
                    current_date.month
                )

                current_year = (
                    current_date.year % 100
                )

                # INVALID MONTH

                if (
                    expiry_month < 1
                    or
                    expiry_month > 12
                ):

                    messages.error(
                        request,
                        'Invalid Expiry Month'
                    )

                    return redirect('checkout')

                # EXPIRED YEAR

                if expiry_year < current_year:

                    messages.error(
                        request,
                        'Card Expired'
                    )

                    return redirect('checkout')

                # EXPIRED MONTH

                if (
                    expiry_year == current_year
                    and
                    expiry_month <= current_month
                ):

                    messages.error(
                        request,
                        'Card Expired'
                    )

                    return redirect('checkout')

            except:

                messages.error(
                    request,
                    'Expiry Format Must Be MM/YY'
                )

                return redirect('checkout')

        # CREATE PAYMENT

        Payment.objects.create(

            order=order,

            user=user,

            payment_method=payment_method,

            total_amount=total,

            payment_status=payment_status,

            upi_id=upi_id,

            card_holder_name=card_holder_name,

            card_last_4_digits=card_last_4_digits,

            expiry_date=expiry_date
        )

        # ADMIN NOTIFICATION

        Notification.objects.create(

            title='New Order Received',

            message=f'''
            New order received.
            Order ID:
            {order.order_id}
            '''
        )

        # CLEAR CART

        cart_items.delete()

        messages.success(
            request,
            'Order Placed Successfully'
        )

        return redirect('view_categories')

    context = {

        'user': user,

        'cart_items': cart_items,

        'total': total
    }

    return render(
        request,
        'user/checkout.html',
        context
    )

# BUY NOW PAGE

def buy_now(request, gift_id):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    gift = Gift.objects.get(
        id=gift_id
    )

    # OUT OF STOCK

    if gift.stock <= 0:

        messages.error(
            request,
            'Product Out Of Stock'
        )

        return redirect(
            'product_details',
            gift_id=gift.id
        )

    quantity = 1

    subtotal = gift.price * quantity

    context = {

        'user': user,

        'gift': gift,

        'quantity': quantity,

        'subtotal': subtotal
    }

    return render(
        request,
        'user/buy_now.html',
        context
    )


# DIRECT CHECKOUT (BUY NOW)

def direct_checkout(request, gift_id):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    gift = Gift.objects.get(
        id=gift_id
    )

    quantity = int(
        request.POST.get('quantity')
    )

    # PERSONALIZED DATA

    custom_message = request.POST.get(
        'custom_message'
    )

    uploaded_photo = request.FILES.get(
        'uploaded_photo'
    )

    # SAVE MESSAGE INTO SESSION

    request.session[
        'custom_message'
    ] = custom_message

    # SAVE IMAGE TEMPORARILY

    if uploaded_photo:

        fs = FileSystemStorage()

        filename = fs.save(
            uploaded_photo.name,
            uploaded_photo
        )

        request.session[
            'uploaded_photo'
        ] = filename

    # STOCK CHECK

    if quantity > gift.stock:

        messages.error(
            request,
            'Selected Quantity Not Available'
        )

        return redirect(
            'buy_now',
            gift_id=gift.id
        )

    subtotal = (
        gift.price * quantity
    )

    # FIRST LOAD CHECKOUT PAGE

    if not request.POST.get('full_name'):

        context = {

            'user': user,

            'gift': gift,

            'quantity': quantity,

            'subtotal': subtotal,

            'custom_message': custom_message
        }

        return render(
            request,
            'user/direct_checkout.html',
            context
        )

    # SHIPPING DETAILS

    full_name = request.POST.get(
        'full_name'
    )

    phone = request.POST.get(
        'phone'
    )

    place = request.POST.get(
        'place'
    )

    address = request.POST.get(
        'address'
    )

    payment_method = request.POST.get(
        'payment_method'
    )

    # PHONE VALIDATION

    if not phone.isdigit():

        messages.error(
            request,
            'Phone Must Contain Digits'
        )

        return redirect(
            'buy_now',
            gift_id=gift.id
        )

    if len(phone) != 10:

        messages.error(
            request,
            'Phone Must Be 10 Digits'
        )

        return redirect(
            'buy_now',
            gift_id=gift.id
        )

    # CREATE ORDER ID

    order_id = 'ORD-' + str(
        uuid.uuid4().hex[:10].upper()
    )

    # CREATE ORDER

    order = Order.objects.create(

        user=user,

        order_id=order_id,

        full_name=full_name,

        phone=phone,

        address=address,

        place=place,

        total_amount=subtotal,

        payment_method=payment_method
    )

    # CREATE ORDER ITEM

    order_item = OrderItem.objects.create(

        order=order,

        gift=gift,

        quantity=quantity,

        price=gift.price,

        subtotal=subtotal
    )

    # SAVE PERSONALIZED DETAILS

    if gift.is_personalized:

        uploaded_photo_name = request.session.get(
            'uploaded_photo'
        )

        custom_message = request.session.get(
            'custom_message'
        )

        PersonalizedGift.objects.create(

            order_item=order_item,

            custom_message=custom_message,

            uploaded_photo=uploaded_photo_name
        )

        # CLEAR SESSION

        request.session.pop(
            'uploaded_photo',
            None
        )

        request.session.pop(
            'custom_message',
            None
        )

    # REDUCE STOCK

    gift.stock -= quantity

    gift.save()

    # PAYMENT VARIABLES

    payment_status = 'SUCCESS'

    upi_id = None

    card_holder_name = None

    card_last_4_digits = None

    expiry_date = None

    # COD

    if payment_method == 'COD':

        payment_status = 'PENDING'

    # UPI

    elif payment_method == 'UPI':

        upi_id = request.POST.get(
            'upi_id'
        )

    # CARD

    elif payment_method == 'CARD':

        card_holder_name = request.POST.get(
            'card_holder_name'
        )

        card_number = request.POST.get(
            'card_number'
        )

        expiry_date = request.POST.get(
            'expiry_date'
        )

        card_last_4_digits = (
            card_number[-4:]
        )

    # CREATE PAYMENT

    Payment.objects.create(

        order=order,

        user=user,

        payment_method=payment_method,

        total_amount=subtotal,

        payment_status=payment_status,

        upi_id=upi_id,

        card_holder_name=card_holder_name,

        card_last_4_digits=card_last_4_digits,

        expiry_date=expiry_date
    )

    # NOTIFICATION

    Notification.objects.create(

        title='New Order Received',

        message=f'''
        New order received.
        Order ID:
        {order.order_id}
        '''
    )

    messages.success(
        request,
        'Order Placed Successfully'
    )

    return redirect(
        'view_categories'
    )

# MY ORDERS

def my_orders(request):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    orders = Order.objects.filter(
        user=user
    ).order_by('-created_at')

    context = {
        'orders': orders
    }

    return render(
        request,
        'user/my_orders.html',
        context
    )

# ORDER DETAILS

def order_details(request, order_id):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    order = Order.objects.get(
        id=order_id,
        user=user
    )

    order_items = OrderItem.objects.filter(
        order=order
    )

    payment = Payment.objects.filter(
        order=order
    ).first()

    context = {

        'order': order,

        'order_items': order_items,

        'payment': payment
    }

    return render(
        request,
        'user/order_details.html',
        context
    )

# CANCEL ORDER
def cancel_order(request, order_id):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    order = Order.objects.get(
        id=order_id,
        user=user
    )

    # ALREADY CANCELLED

    if (
        order.order_status == 'CANCELLED'
        or
        order.order_status == 'REFUNDED'
    ):

        messages.error(
            request,
            'Order Already Cancelled'
        )

        return redirect(
            'order_details',
            order_id=order.id
        )

    # DELIVERED ORDER CANNOT CANCEL

    if order.order_status == 'DELIVERED':

        messages.error(
            request,
            'Delivered Order Cannot Be Cancelled'
        )

        return redirect(
            'order_details',
            order_id=order.id
        )

    # RESTORE STOCK

    order_items = OrderItem.objects.filter(
        order=order
    )

    for item in order_items:

        item.gift.stock += item.quantity

        item.gift.save()

    # PAYMENT DETAILS

    payment = Payment.objects.filter(
        order=order
    ).first()

    # COD PAYMENT

    if payment.payment_method == 'COD':

        order.order_status = 'CANCELLED'

        refund_message = '''
        Order Cancelled Successfully.
        '''

    # UPI / CARD PAYMENT

    else:

        order.order_status = 'CANCELLED'

        refund_message = '''
        Order Cancelled Successfully.

        Refund Will Be Credited
        Within 7 Working Days.
        '''

    # SAVE ORDER

    order.save()

    # ADMIN NOTIFICATION

    Notification.objects.create(

        title='Order Cancelled',

        message=f'''
        Order Cancelled.
        Order ID:
        {order.order_id}
        '''
    )

    # USER SUCCESS MESSAGE

    messages.success(
        request,
        refund_message
    )

    return redirect(
        'order_details',
        order_id=order.id
    )

# ADD PRODUCT REVIEW

def add_product_review(request, gift_id):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    gift = Gift.objects.get(
        id=gift_id
    )

    # CHECK PURCHASED OR NOT

    purchased = OrderItem.objects.filter(
        order__user=user,
        gift=gift,
        order__order_status='DELIVERED'
    ).exists()

    if not purchased:

        messages.error(
            request,
            'You Can Review Only Purchased Products'
        )

        return redirect(
            'product_details',
            gift_id=gift.id
        )

    # ALREADY REVIEWED

    already_reviewed = ProductReview.objects.filter(
        user=user,
        gift=gift
    ).exists()

    if already_reviewed:

        messages.error(
            request,
            'You Already Reviewed This Product'
        )

        return redirect(
            'product_details',
            gift_id=gift.id
        )

    if request.method == 'POST':

        rating = request.POST.get('rating')

        review = request.POST.get('review')

        ProductReview.objects.create(

            user=user,

            gift=gift,

            rating=rating,

            review=review
        )

        messages.success(
            request,
            'Review Added Successfully'
        )

        return redirect(
            'product_details',
            gift_id=gift.id
        )

# ADD SITE FEEDBACK

def add_site_feedback(request):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    if request.method == 'POST':

        feedback_type = request.POST.get(
            'feedback_type'
        )

        rating = request.POST.get(
            'rating'
        )

        subject = request.POST.get(
            'subject'
        )

        message = request.POST.get(
            'message'
        )

        SiteFeedback.objects.create(

            user=user,

            feedback_type=feedback_type,

            rating=rating,

            subject=subject,

            message=message
        )

        messages.success(
            request,
            'Feedback Submitted Successfully'
        )

        return redirect(
            'my_site_feedbacks'
        )

    return render(
        request,
        'user/add_site_feedback.html'
    )

# MY SITE FEEDBACKS

def my_site_feedbacks(request):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    feedbacks = SiteFeedback.objects.filter(
        user=user
    ).order_by('-created_at')

    context = {
        'feedbacks': feedbacks
    }

    return render(
        request,
        'user/my_site_feedbacks.html',
        context
    )

# ADD REMINDER

def add_reminder(request):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    if request.method == 'POST':

        person_name = request.POST.get(
            'person_name'
        )

        occasion_type = request.POST.get(
            'occasion_type'
        )

        event_date = request.POST.get(
            'event_date'
        )

        reminder_days_before = request.POST.get(
            'reminder_days_before'
        )

        message = request.POST.get(
            'message'
        )

        OccasionReminder.objects.create(

            user=user,

            person_name=person_name,

            occasion_type=occasion_type,

            event_date=event_date,

            reminder_days_before=reminder_days_before,

            message=message
        )

        messages.success(
            request,
            'Reminder Added Successfully'
        )

        return redirect(
            'my_reminders'
        )

    return render(
        request,
        'user/add_reminder.html'
    )


# MY REMINDERS

def my_reminders(request):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    reminders = OccasionReminder.objects.filter(
        user=user
    ).order_by('event_date')

    context = {

        'reminders': reminders
    }

    return render(
        request,
        'user/my_reminders.html',
        context
    )


# DELETE REMINDER

def delete_reminder(request,
                    reminder_id):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    reminder = OccasionReminder.objects.get(

        id=reminder_id,
        user=user
    )

    reminder.delete()

    messages.success(
        request,
        'Reminder Deleted Successfully'
    )

    return redirect(
        'my_reminders'
    )

# EDIT REMINDER

def edit_reminder(request,
                  reminder_id):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    reminder = OccasionReminder.objects.get(

        id=reminder_id,
        user=user
    )

    if request.method == 'POST':

        reminder.person_name = request.POST.get(
            'person_name'
        )

        reminder.occasion_type = request.POST.get(
            'occasion_type'
        )

        reminder.event_date = request.POST.get(
            'event_date'
        )

        reminder.reminder_days_before = request.POST.get(
            'reminder_days_before'
        )

        reminder.message = request.POST.get(
            'message'
        )

        reminder.save()

        messages.success(
            request,
            'Reminder Updated Successfully'
        )

        return redirect(
            'my_reminders'
        )

    context = {

        'reminder': reminder
    }

    return render(
        request,
        'user/edit_reminder.html',
        context
    )

# MY NOTIFICATIONS

def my_notifications(request):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    unread_notifications = ReminderNotification.objects.filter(

        user=user,

        is_read=False

    ).order_by('-created_at')

    read_notifications = ReminderNotification.objects.filter(

        user=user,

        is_read=True

    ).order_by('-created_at')

    context = {

        'unread_notifications': unread_notifications,

        'read_notifications': read_notifications
    }

    return render(

        request,

        'user/my_notifications.html',

        context
    )

# MARK SINGLE READ

def mark_notification_read(request,
                           notification_id):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    notification = ReminderNotification.objects.get(

        id=notification_id,

        user=user
    )

    notification.is_read = True

    notification.save()

    return redirect('my_notifications')


# MARK ALL READ

def mark_all_read(request):

    if 'user_id' not in request.session:

        return redirect('login')

    user = UserRegister.objects.get(
        id=request.session['user_id']
    )

    ReminderNotification.objects.filter(

        user=user,

        is_read=False

    ).update(is_read=True)

    messages.success(
        request,
        'All Notifications Marked As Read'
    )

    return redirect('my_notifications')



from django.core.mail import send_mail
from django.http import HttpResponse

def test_mail(request):

    send_mail(
        'Test Mail',
        'Email Working Successfully',
        '[EMAIL_ADDRESS]',
        ['[EMAIL_ADDRESS]'],
        fail_silently=False
    )

    return HttpResponse('Mail Sent')