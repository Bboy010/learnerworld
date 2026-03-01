from django.contrib import admin
from .models import Category, Course, Module, Lesson, Enrollment, LessonProgress, Certificate


class ModuleInline(admin.TabularInline):
    model = Module
    extra = 1
    fields = ['title', 'description', 'order']
    show_change_link = True  # Permet de cliquer pour aller modifier le module + ses leçons


class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 1
    fields = ['title', 'description', 'content_type', 'video_url', 'text_content', 'file',
              'duration_minutes', 'is_preview', 'order']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'course_count', 'order']
    list_editable = ['order']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'instructor', 'level', 'is_published', 'is_free',
                    'enrolled_count', 'total_modules', 'total_lessons', 'created_at']
    list_filter = ['is_published', 'is_free', 'level', 'category']
    list_editable = ['is_published', 'is_free']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ModuleInline]

    actions = ['publish_courses', 'unpublish_courses', 'make_free', 'make_paid']

    @admin.action(description="✅ Publier les cours sélectionnés")
    def publish_courses(self, request, queryset):
        count = queryset.update(is_published=True)
        self.message_user(request, f"{count} cours publié(s).")

    @admin.action(description="🚫 Suspendre (dépublier) les cours sélectionnés")
    def unpublish_courses(self, request, queryset):
        count = queryset.update(is_published=False)
        self.message_user(request, f"{count} cours suspendu(s).")

    @admin.action(description="🆓 Rendre gratuit")
    def make_free(self, request, queryset):
        queryset.update(is_free=True)

    @admin.action(description="💰 Rendre payant")
    def make_paid(self, request, queryset):
        queryset.update(is_free=False)

    fieldsets = (
        ('Informations du cours', {
            'fields': ('title', 'slug', 'short_description', 'description', 'programme',
                       'thumbnail', 'promo_video_url', 'category', 'instructor')
        }),
        ('Paramètres', {
            'fields': ('level', 'duration_weeks', 'is_published', 'is_free', 'skills')
        }),
    )


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'lesson_count', 'order']
    list_filter = ['course']
    list_editable = ['order']
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'module', 'content_type', 'duration_minutes', 'is_preview', 'order']
    list_filter = ['content_type', 'is_preview', 'module__course']
    search_fields = ['title']
    list_editable = ['order', 'is_preview']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'enrolled_at', 'completed', 'progress']
    list_filter = ['completed', 'course']
    search_fields = ['user__username', 'user__email', 'course__title']
    readonly_fields = ['enrolled_at']


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ['certificate_id', 'user', 'course', 'issued_at']
    list_filter = ['course']
    search_fields = ['certificate_id', 'user__username', 'user__email', 'course__title']
    readonly_fields = ['certificate_id', 'issued_at', 'pdf_file']
