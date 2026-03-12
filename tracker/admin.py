from django.contrib import admin
from .models import Pet, FinderReport

@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'breed', 'is_lost', 'created_at')
    list_filter = ('is_lost', 'breed')
    search_fields = ('name', 'owner__username', 'public_id')
    readonly_fields = ('public_id', 'qr_code')

@admin.register(FinderReport)
class FinderReportAdmin(admin.ModelAdmin):
    list_display = ('pet', 'finder_name', 'timestamp')
    readonly_fields = ('timestamp',)
# Register your models here.
