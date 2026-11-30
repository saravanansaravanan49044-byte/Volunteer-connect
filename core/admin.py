
from django.contrib import admin

from .models import (
    User,
    Event,
    Zone,
    Shift,
    ShiftSignup,
    Attendance,
    Announcement,
    AuditLog
)


admin.site.register(User)
admin.site.register(Event)
admin.site.register(Zone)
admin.site.register(Shift)
admin.site.register(ShiftSignup)
admin.site.register(Attendance)
admin.site.register(Announcement)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('action', 'details', 'user__username')
    readonly_fields = ('user', 'action', 'details', 'created_at')
