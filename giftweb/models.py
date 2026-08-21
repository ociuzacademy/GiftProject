from django.db import models

# Create your models here.

class Tbl_Admin(models.Model):
    username=models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    role=models.CharField(max_length=100,default='admin')
    def __str__(self):
        return self.username

class UserRegister(models.Model):
    STATUS_CHOICES = (
        ('ACTIVE', 'ACTIVE'),
        ('BLOCKED', 'BLOCKED'),
    )

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    password = models.CharField(max_length=100)
    address = models.TextField()
    profile_image = models.ImageField(upload_to='profile_images/',null=True,blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ACTIVE')
    role=models.CharField(max_length=100,default='user')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class GiftCategory(models.Model):

    STATUS_CHOICES = (
        ('ACTIVE', 'ACTIVE'),
        ('INACTIVE', 'INACTIVE'),
    )

    category_name = models.CharField(max_length=100)
    description = models.TextField()
    category_image = models.ImageField(upload_to='category_images/')
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='ACTIVE')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.category_name

class Gift(models.Model):

    STATUS_CHOICES = (
        ('ACTIVE', 'ACTIVE'),
        ('INACTIVE', 'INACTIVE'),
    )

    category = models.ForeignKey(
        GiftCategory,
        on_delete=models.CASCADE
    )

    gift_name = models.CharField(max_length=200)

    description = models.TextField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    stock = models.IntegerField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ACTIVE'
    )
    delivery_date = models.DateField(
        null=True,
        blank=True
    )
    is_personalized = models.BooleanField(
        default=False
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.gift_name


class GiftImage(models.Model):

    gift = models.ForeignKey(
        Gift,
        on_delete=models.CASCADE,
        related_name='gift_images'
    )

    image = models.ImageField(
        upload_to='gift_images/'
    )

    def __str__(self):
        return self.gift.gift_name

class Wishlist(models.Model):

    user = models.ForeignKey(
        UserRegister,
        on_delete=models.CASCADE
    )

    gift = models.ForeignKey(
        Gift,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        unique_together = ['user', 'gift']

    def __str__(self):

        return f"{self.user.name} - {self.gift.gift_name}"

class Cart(models.Model):

    user = models.ForeignKey(
        UserRegister,
        on_delete=models.CASCADE
    )

    gift = models.ForeignKey(
        Gift,
        on_delete=models.CASCADE
    )

    quantity = models.IntegerField(default=1)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        unique_together = ['user', 'gift']

    def __str__(self):

        return f"{self.user.name} - {self.gift.gift_name}"

class Order(models.Model):

    STATUS_CHOICES = (
        ('PENDING', 'PENDING'),
        ('CONFIRMED', 'CONFIRMED'),
        ('SHIPPED', 'SHIPPED'),
        ('DELIVERED', 'DELIVERED'),
        ('CANCELLED', 'CANCELLED'),
        ('REFUNDED','REFUNDED')
    )

    PAYMENT_CHOICES = (
        ('COD', 'COD'),
        ('UPI', 'UPI'),
        ('CARD', 'CARD'),
    )

    user = models.ForeignKey(
        UserRegister,
        on_delete=models.CASCADE
    )

    order_id = models.CharField(
        max_length=100,
        unique=True
    )

    full_name = models.CharField(max_length=200)

    phone = models.CharField(max_length=15)

    address = models.TextField()

    place = models.CharField(max_length=200)

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES
    )

    order_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.order_id

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='order_items'
    )

    gift = models.ForeignKey(
        Gift,
        on_delete=models.CASCADE
    )

    quantity = models.IntegerField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):

        return self.order.order_id

class Payment(models.Model):

    STATUS_CHOICES = (
        ('PENDING', 'PENDING'),
        ('SUCCESS', 'SUCCESS'),
        ('FAILED', 'FAILED'),
    )

    PAYMENT_CHOICES = (
        ('COD', 'COD'),
        ('UPI', 'UPI'),
        ('CARD', 'CARD'),
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE
    )

    user = models.ForeignKey(
        UserRegister,
        on_delete=models.CASCADE
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    # UPI

    upi_id = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    # CARD

    card_holder_name = models.CharField(
        max_length=200,
        null=True,
        blank=True
    )

    card_last_4_digits = models.CharField(
        max_length=4,
        null=True,
        blank=True
    )

    expiry_date = models.CharField(
        max_length=10,
        null=True,
        blank=True
    )

    cvv = models.CharField(
        max_length=3,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.order.order_id

class Notification(models.Model):

    title = models.CharField(max_length=200)

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.title

class ProductReview(models.Model):

    RATING_CHOICES = (
        (1, '1 Star'),
        (2, '2 Stars'),
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    )

    user = models.ForeignKey(
        UserRegister,
        on_delete=models.CASCADE
    )

    gift = models.ForeignKey(
        Gift,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    rating = models.IntegerField(
        choices=RATING_CHOICES
    )

    review = models.TextField()

    # NEW FIELD

    admin_reply = models.TextField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return f"{self.user.name} - {self.gift.gift_name}"


class SiteFeedback(models.Model):

    RATING_CHOICES = (
        (1, '1 Star'),
        (2, '2 Stars'),
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    )

    FEEDBACK_TYPES = (
        ('FEEDBACK', 'FEEDBACK'),
        ('COMPLAINT', 'COMPLAINT'),
        ('SUGGESTION', 'SUGGESTION'),
    )

    user = models.ForeignKey(
        UserRegister,
        on_delete=models.CASCADE
    )

    feedback_type = models.CharField(
        max_length=20,
        choices=FEEDBACK_TYPES
    )

    rating = models.IntegerField(
        choices=RATING_CHOICES
    )

    subject = models.CharField(
        max_length=200
    )

    message = models.TextField()

    admin_reply = models.TextField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.subject

class PersonalizedGift(models.Model):

    order_item = models.ForeignKey(
        OrderItem,
        on_delete=models.CASCADE,
        related_name='personalized_details'
    )

    custom_message = models.TextField(
        null=True,
        blank=True
    )

    uploaded_photo = models.ImageField(
        upload_to='personalized_gifts/',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.order_item.order.order_id

class OccasionReminder(models.Model):

    OCCASION_CHOICES = (

        ('BIRTHDAY', 'BIRTHDAY'),
        ('ANNIVERSARY', 'ANNIVERSARY'),
        ('WEDDING', 'WEDDING'),
        ('VALENTINE', 'VALENTINE'),
        ('OTHER', 'OTHER'),
    )

    user = models.ForeignKey(
        UserRegister,
        on_delete=models.CASCADE
    )

    person_name = models.CharField(
        max_length=200
    )

    occasion_type = models.CharField(
        max_length=30,
        choices=OCCASION_CHOICES
    )

    event_date = models.DateField()

    reminder_days_before = models.IntegerField(
        default=3
    )

    message = models.TextField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.person_name


class ReminderNotification(models.Model):

    user = models.ForeignKey(
        UserRegister,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=200
    )

    message = models.TextField()

    is_read = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.title