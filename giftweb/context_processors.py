from .models import Notification

def notification_count(request):

    unread_count = Notification.objects.filter(
        is_read=False
    ).count()

    return {

        'unread_count': unread_count
    }

from .models import ReminderNotification
from .models import UserRegister


def reminder_notification_count(request):

    reminder_unread_count = 0

    if 'user_id' in request.session:

        try:

            user = UserRegister.objects.get(
                id=request.session['user_id']
            )

            reminder_unread_count = ReminderNotification.objects.filter(

                user=user,

                is_read=False

            ).count()

        except:

            pass

    return {

        'reminder_unread_count': reminder_unread_count
    }