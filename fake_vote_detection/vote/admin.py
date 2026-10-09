from django.contrib import admin
from .models import Candidate, Vote, Profile,Party,Department
from django.utils.html import format_html
from django.contrib.auth.models import User
from django.utils.crypto import get_random_string
@admin.register(Party)
class PartyAdmin(admin.ModelAdmin):
    list_display = ('name', 'logo_tag')
    readonly_fields = ('logo_tag',)
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
# ---------------------------------------------------------
# 1. CANDIDATE ADMIN — Admin + Superadmin can do everything
# ---------------------------------------------------------
def get_all_fields(model):
    """Return all field names except photo"""
    fields = []
    for field in model._meta.get_fields():
        # Skip reverse relations
        if field.many_to_many or field.one_to_many:
            continue
        
        # Skip photo field (since we already show photo_tag)
        if field.name == 'photo':
            continue
        
        fields.append(field.name)
    return fields

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ['photo_tag'] + get_all_fields(Candidate)  # Add photo preview first
    search_fields = ('name', 'party')         # Add more if needed
    # Everyone can see the model
    def has_module_permission(self, request):
        return True
    def photo_tag(self, obj):
        if obj.photo:  # Assuming field name is "photo"
            return format_html('<img src="{}" width="60" height="60" style="border-radius:5px;" />'.format(obj.photo.url))
        return "No Image"

        photo_tag.short_description = "Photo"
    # Allow everyone (admin + superadmin) to add
    def has_add_permission(self, request):
        return True

    # Allow everyone to edit
    def has_change_permission(self, request, obj=None):
        return True

    # Allow everyone to delete
    def has_delete_permission(self, request, obj=None):
        return True


# ---------------------------------------------------------
# 2. PROFILE ADMIN — Admin can add users
# ---------------------------------------------------------
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    exclude = ('user',)
    list_display = ('full_name', 'mobile', 'aadhaar_number', 'department', 'photo_tag')
    search_fields = ('full_name', 'mobile', 'aadhaar_number')

    def photo_tag(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="60" height="60" style="border-radius:5px; object-fit:cover;" />', obj.photo.url)
        return "No Image"
    photo_tag.short_description = "Photo"

    def save_model(self, request, obj, form, change):
        # Create linked user automatically
        if not obj.user:
            username = obj.mobile
            password = get_random_string(length=10)
            user = User.objects.create_user(username=username, password=password)
            obj.user = user

        super().save_model(request, obj, form, change)



# ---------------------------------------------------------
# 3. VOTE ADMIN — Tell me if admin can edit or only view
# ---------------------------------------------------------
@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'candidate', 'timestamp')
    search_fields = ('full_name', 'email', 'phone')
    list_filter = ('candidate', 'department')

    # ❓ If admin should edit votes: return True
    # ❓ If admin should NOT edit votes: return False
    # Tell me which one you want.
    def has_add_permission(self, request):
        return False  # users should not add vote from admin

    def has_change_permission(self, request, obj=None):
        return False  # default: admin cannot edit vote

    def has_delete_permission(self, request, obj=None):
        return False

  

