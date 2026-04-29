from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Avg, Count
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.urls import reverse

from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.contrib.filters.admin import RangeDateFilter, ChoicesDropdownFilter
from unfold.decorators import display, action

from .models import (
    Student, Group, Team, TeamMembership,
    StudyMonth, Lesson, Attendance, Homework, ExtraPoints
)


# ─── INLINES ──────────────────────────────────────────────────────────────────

class AttendanceInline(TabularInline):
    model = Attendance
    extra = 0
    fields = ['student', 'status', 'late_minutes', 'score', 'bonus', 'penalty', 'comment']
    readonly_fields = ['score']
    autocomplete_fields = ['student']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('student', 'lesson')


class HomeworkInline(TabularInline):
    model = Homework
    extra = 0
    fields = ['student', 'score', 'bonus', 'penalty', 'comment', 'file']
    autocomplete_fields = ['student']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('student', 'lesson')


class LessonInline(TabularInline):
    model = Lesson
    extra = 0
    fields = ['order', 'date', 'topic', 'note']
    ordering = ['order']


class TeamMembershipInline(TabularInline):
    model = TeamMembership
    extra = 0
    fields = ['team', 'start_date', 'end_date', 'is_active', 'note']
    readonly_fields = []


class TeamInline(TabularInline):
    model = Team
    extra = 0
    fields = ['name', 'color', 'note']
    show_change_link = True


# ─── STUDENT ADMIN ────────────────────────────────────────────────────────────

@admin.register(Student)
class StudentAdmin(ModelAdmin):
    list_display = [
        'full_name', 'phone', 'display_current_team',
        'display_active', 'created_at'
    ]
    list_filter = [
        'active',
        ('team_memberships__team__group', ChoicesDropdownFilter),
    ]
    search_fields = ['full_name', 'phone', 'username', 'note']
    readonly_fields = ['created_at', 'display_score_summary']
    inlines = [TeamMembershipInline]
    list_per_page = 30

    fieldsets = [
        ("Asosiy ma'lumotlar", {
            "fields": ['full_name', 'phone', 'username', 'active', 'note'],
            "classes": ["tab"],
        }),
        ("Statistika", {
            "fields": ['display_score_summary', 'created_at'],
            "classes": ["tab"],
        }),
    ]

    @display(description="Joriy jamoa", label=True)
    def display_current_team(self, obj):
        team = obj.get_current_team()
        if team:
            return format_html(
                '<span style="background:{};color:#fff;padding:2px 10px;border-radius:12px;font-size:12px">{}</span>',
                team.color, team.name
            )
        return format_html('<span style="color:#999">—</span>')

    @display(description="Faol", boolean=True)
    def display_active(self, obj):
        return obj.active

    @display(description="Ball xulosasi")
    def display_score_summary(self, obj):
        active_month = StudyMonth.objects.filter(is_active=True, is_closed=False).first()
        if not active_month:
            return "Faol o'quv oyi yo'q"
        score = obj.get_score_for_month(active_month)
        color = '#22c55e' if score['total'] >= 150 else ('#f59e0b' if score['total'] >= 100 else '#ef4444')
        return format_html(
            '''
            <div style="display:flex;gap:16px;flex-wrap:wrap">
                <div style="text-align:center">
                    <div style="font-size:11px;color:#888">Davomat</div>
                    <div style="font-size:20px;font-weight:700;color:#3b82f6">{}</div>
                </div>
                <div style="text-align:center">
                    <div style="font-size:11px;color:#888">Vazifa</div>
                    <div style="font-size:20px;font-weight:700;color:#8b5cf6">{}</div>
                </div>
                <div style="text-align:center">
                    <div style="font-size:11px;color:#888">Qo'shimcha</div>
                    <div style="font-size:20px;font-weight:700;color:#f59e0b">{}</div>
                </div>
                <div style="text-align:center">
                    <div style="font-size:11px;color:#888">JAMI</div>
                    <div style="font-size:24px;font-weight:900;color:{}">{}</div>
                </div>
            </div>
            ''',
            score['attendance_avg'],
            score['homework_avg'],
            score['extra_points'],
            color,
            score['total']
        )

    def bulk_full_score(self, request, queryset):
        active_month = StudyMonth.objects.filter(is_active=True, is_closed=False).first()
        if not active_month:
            self.message_user(request, "Faol o'quv oyi topilmadi!", messages.ERROR)
            return
        count = 0
        for student in queryset:
            Attendance.objects.filter(
                student=student,
                lesson__study_month=active_month,
                status='ABSENT'
            ).update(status='ON_TIME')
            count += 1
        self.message_user(request, f"{count} o'quvchining davomati yangilandi.")
    bulk_full_score.short_description = "✅ Tanlanganlarga 100 ball (Davomat)"

    actions = ['bulk_full_score']


# ─── GROUP ADMIN ──────────────────────────────────────────────────────────────

@admin.register(Group)
class GroupAdmin(ModelAdmin):
    list_display = ['name', 'display_active', 'display_team_count', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    inlines = [TeamInline]

    @display(description="Faol", boolean=True)
    def display_active(self, obj):
        return obj.is_active

    @display(description="Jamoalar soni")
    def display_team_count(self, obj):
        count = obj.teams.count()
        return format_html('<strong>{}</strong> jamoa', count)


# ─── TEAM ADMIN ───────────────────────────────────────────────────────────────

@admin.register(Team)
class TeamAdmin(ModelAdmin):
    list_display = ['display_color_name', 'group', 'display_member_count', 'display_score']
    list_filter = [('group', ChoicesDropdownFilter)]
    search_fields = ['name', 'note']

    @display(description="Jamoa")
    def display_color_name(self, obj):
        return format_html(
            '<span style="display:flex;align-items:center;gap:8px">'
            '<span style="width:16px;height:16px;border-radius:50%;background:{};display:inline-block"></span>'
            '<strong>{}</strong></span>',
            obj.color, obj.name
        )

    @display(description="A'zolar")
    def display_member_count(self, obj):
        count = obj.get_active_members().count()
        return format_html('<span style="font-weight:600">{}</span> kishi', count)

    @display(description="Oylik ball")
    def display_score(self, obj):
        month = StudyMonth.objects.filter(is_active=True, is_closed=False).first()
        if not month:
            return "—"
        score = obj.get_score_for_month(month)
        total = score['total']
        color = '#22c55e' if total >= 150 else ('#f59e0b' if total >= 100 else '#ef4444')
        return format_html(
            '<span style="font-weight:700;font-size:16px;color:{}">{}</span>',
            color, total
        )


# ─── TEAM MEMBERSHIP ADMIN ────────────────────────────────────────────────────

@admin.register(TeamMembership)
class TeamMembershipAdmin(ModelAdmin):
    list_display = ['student', 'team', 'start_date', 'end_date', 'display_active']
    list_filter = [
        'is_active',
        ('team__group', ChoicesDropdownFilter),
        ('team', ChoicesDropdownFilter),
    ]
    search_fields = ['student__full_name', 'team__name']
    autocomplete_fields = ['student', 'team']
    date_hierarchy = 'start_date'

    @display(description="Faol", boolean=True)
    def display_active(self, obj):
        return obj.is_active

    def save_model(self, request, obj, form, change):
        """Yangi a'zolik saqlanganda eski yopiladi"""
        super().save_model(request, obj, form, change)
        if obj.is_active:
            self.message_user(
                request,
                f"✅ {obj.student} → {obj.team} jamoasiga biriktirildi. Oldingi jamoa yopildi.",
                messages.SUCCESS
            )


# ─── STUDY MONTH ADMIN ────────────────────────────────────────────────────────

@admin.register(StudyMonth)
class StudyMonthAdmin(ModelAdmin):
    list_display = ['name', 'group', 'start_date', 'end_date', 'lessons_count', 'display_active', 'display_closed']
    list_filter = [
        'is_active', 'is_closed',
        ('group', ChoicesDropdownFilter),
    ]
    search_fields = ['name', 'note']
    inlines = [LessonInline]
    readonly_fields = ['display_ranking_table']

    fieldsets = [
        ("Asosiy", {
            "fields": ['name', 'group', 'start_date', 'end_date', 'lessons_count', 'note'],
            "classes": ["tab"],
        }),
        ("Holat", {
            "fields": ['is_active', 'is_closed'],
            "classes": ["tab"],
        }),
        ("Ranking", {
            "fields": ['display_ranking_table'],
            "classes": ["tab"],
        }),
    ]

    @display(description="Faol", boolean=True)
    def display_active(self, obj):
        return obj.is_active

    @display(description="Yopilgan", boolean=True)
    def display_closed(self, obj):
        return obj.is_closed

    @display(description="Joriy ranking")
    def display_ranking_table(self, obj):
        teams = Team.objects.filter(group=obj.group)
        rows = []
        team_scores = []
        for team in teams:
            score = team.get_score_for_month(obj)
            team_scores.append((team, score))
        team_scores.sort(key=lambda x: x[1]['total'], reverse=True)

        for i, (team, score) in enumerate(team_scores):
            medal = ['🥇', '🥈', '🥉'][i] if i < 3 else f"{i+1}."
            color = '#22c55e' if score['total'] >= 150 else ('#f59e0b' if score['total'] >= 100 else '#ef4444')
            rows.append(format_html(
                '<tr><td>{}</td><td><span style="color:{};font-weight:600">{}</span></td>'
                '<td>{}</td><td>{}</td><td>{}</td><td style="font-weight:700;color:{}">{}</td></tr>',
                medal, team.color, team.name,
                score['member_count'],
                score['attendance_avg'],
                score['homework_avg'],
                color, score['total']
            ))

        return format_html(
            '<table style="width:100%;border-collapse:collapse">'
            '<thead><tr style="background:#f1f5f9">'
            '<th style="padding:8px;text-align:left">#</th>'
            '<th>Jamoa</th><th>A\'zolar</th>'
            '<th>Davomat</th><th>Vazifa</th><th>JAMI</th>'
            '</tr></thead><tbody>{}</tbody></table>',
            format_html(''.join(str(r) for r in rows))
        )

    def close_month(self, request, queryset):
        queryset.update(is_closed=True, is_active=False)
        self.message_user(request, f"{queryset.count()} oy yopildi.")
    close_month.short_description = "🔒 Oyni yopish"

    actions = ['close_month']


# ─── LESSON ADMIN ─────────────────────────────────────────────────────────────

@admin.register(Lesson)
class LessonAdmin(ModelAdmin):
    list_display = [
        'display_order', 'display_topic', 'study_month', 'date',
        'display_attendance_count', 'display_homework_count',
        'display_actions',
    ]
    list_filter = [
        ('study_month__group', ChoicesDropdownFilter),
        ('study_month', ChoicesDropdownFilter),
    ]
    search_fields = ['topic', 'note']
    date_hierarchy = 'date'
    list_per_page = 20

    @display(description="#")
    def display_order(self, obj):
        return format_html(
            '<span style="font-weight:700;font-size:15px;color:#94a3b8">#{}</span>',
            obj.order
        )

    @display(description="Mavzu")
    def display_topic(self, obj):
        topic = obj.topic or "—"
        return format_html('<span style="font-weight:500">{}</span>', topic)

    @display(description="Davomat")
    def display_attendance_count(self, obj):
        total = obj.attendances.count()
        if total == 0:
            return format_html('<span style="color:#94a3b8">—</span>')
        on_time = obj.attendances.filter(status="ON_TIME").count()
        late = obj.attendances.filter(status="LATE").count()
        absent = obj.attendances.filter(status="ABSENT").count()
        return format_html(
            '<span style="font-size:12px">✅{} ⏰{} ❌{}</span>',
            on_time, late, absent
        )

    @display(description="Vazifa o'rt.")
    def display_homework_count(self, obj):
        from django.db.models import Avg
        count = obj.homeworks.count()
        if count == 0:
            return format_html('<span style="color:#94a3b8">—</span>')
        avg = obj.homeworks.aggregate(a=Avg("score"))["a"] or 0
        color = "#22c55e" if avg >= 80 else ("#f59e0b" if avg >= 50 else "#ef4444")
        avg_str = f"{avg:.0f}"
        return format_html(
            '<span style="color:{};font-weight:600">⌀ {}</span>'
            '<span style="color:#94a3b8;font-size:11px"> ({} ta)</span>',
            color, avg_str, count
        )

    @display(description="Amallar")
    def display_actions(self, obj):
        att_url = f"/ranking/lesson/{obj.pk}/attendance/"
        hw_url = f"/ranking/lesson/{obj.pk}/homework/"
        return format_html(
            '<div style="display:flex;gap:6px">'
            '<a href="{}" style="display:inline-flex;align-items:center;gap:4px;'
            'padding:5px 10px;background:#1d4ed8;color:#fff;border-radius:6px;'
            'text-decoration:none;font-size:12px;font-weight:600;white-space:nowrap">'
            '📋 Davomat</a>'
            '<a href="{}" style="display:inline-flex;align-items:center;gap:4px;'
            'padding:5px 10px;background:#7c3aed;color:#fff;border-radius:6px;'
            'text-decoration:none;font-size:12px;font-weight:600;white-space:nowrap">'
            '📝 Vazifa</a>'
            '</div>',
            att_url, hw_url
        )


# ─── ATTENDANCE ADMIN ─────────────────────────────────────────────────────────

@admin.register(Attendance)
class AttendanceAdmin(ModelAdmin):
    list_display = [
        'student', 'lesson', 'display_status',
        'late_minutes', 'display_score', 'bonus', 'penalty'
    ]
    list_filter = [
        ('status', ChoicesDropdownFilter),
        ('lesson__study_month__group', ChoicesDropdownFilter),
        ('lesson__study_month', ChoicesDropdownFilter),
        ('student__team_memberships__team', ChoicesDropdownFilter),
    ]
    search_fields = ['student__full_name', 'comment']
    autocomplete_fields = ['student', 'lesson']
    readonly_fields = ['score', 'created_at']
    list_per_page = 50

    fieldsets = [
        (None, {
            "fields": ['student', 'lesson', 'status', 'late_minutes'],
        }),
        ("Ball", {
            "fields": ['score', 'bonus', 'penalty', 'comment'],
        }),
        ("Meta", {
            "fields": ['created_at'],
            "classes": ["collapse"],
        }),
    ]

    @display(description="Holat", label={
        'ON_TIME': 'success',
        'LATE': 'warning',
        'ABSENT': 'danger',
    })
    def display_status(self, obj):
        return obj.status

    @display(description="Ball")
    def display_score(self, obj):
        score = obj.score
        color = '#22c55e' if score >= 80 else ('#f59e0b' if score >= 50 else '#ef4444')
        return format_html(
            '<span style="font-weight:700;color:{}">{}</span>', color, score
        )

    def mark_on_time(self, request, queryset):
        for att in queryset:
            att.status = 'ON_TIME'
            att.late_minutes = 0
            att.save()
        self.message_user(request, f"{queryset.count()} ta davomat yangilandi.")
    mark_on_time.short_description = "✅ Vaqtida deb belgilash"

    def mark_absent(self, request, queryset):
        for att in queryset:
            att.status = 'ABSENT'
            att.save()
        self.message_user(request, f"{queryset.count()} ta davomat yangilandi.")
    mark_absent.short_description = "❌ Kelmadi deb belgilash"

    def add_bonus_10(self, request, queryset):
        for att in queryset:
            att.bonus += 10
            att.save()
        self.message_user(request, f"{queryset.count()} ta davomatga +10 bonus qo'shildi.")
    add_bonus_10.short_description = "⭐ +10 bonus qo'shish"

    actions = ['mark_on_time', 'mark_absent', 'add_bonus_10']


# ─── HOMEWORK ADMIN ───────────────────────────────────────────────────────────

@admin.register(Homework)
class HomeworkAdmin(ModelAdmin):
    list_display = ['student', 'lesson', 'display_score', 'bonus', 'penalty', 'display_final_score']
    list_filter = [
        ('lesson__study_month__group', ChoicesDropdownFilter),
        ('lesson__study_month', ChoicesDropdownFilter),
    ]
    search_fields = ['student__full_name', 'comment']
    autocomplete_fields = ['student', 'lesson']
    readonly_fields = ['created_at', 'display_final_score']
    list_per_page = 50

    @display(description="Ball")
    def display_score(self, obj):
        score = obj.score
        color = '#22c55e' if score >= 80 else ('#f59e0b' if score >= 50 else '#ef4444')
        return format_html('<span style="color:{};font-weight:600">{}/100</span>', color, score)

    @display(description="Yakuniy ball")
    def display_final_score(self, obj):
        final = obj.final_score
        color = '#22c55e' if final >= 80 else ('#f59e0b' if final >= 50 else '#ef4444')
        return format_html('<strong style="color:{};font-size:16px">{}</strong>', color, final)

    def set_full_score(self, request, queryset):
        queryset.update(score=100)
        self.message_user(request, f"{queryset.count()} ta vazifaga 100 ball berildi.")
    set_full_score.short_description = "💯 100 ball qo'yish"

    def add_bonus_5(self, request, queryset):
        for hw in queryset:
            hw.bonus += 5
            hw.save()
        self.message_user(request, f"{queryset.count()} ta vazifaga +5 bonus qo'shildi.")
    add_bonus_5.short_description = "⭐ +5 bonus"

    actions = ['set_full_score', 'add_bonus_5']


# ─── EXTRA POINTS ADMIN ───────────────────────────────────────────────────────

@admin.register(ExtraPoints)
class ExtraPointsAdmin(ModelAdmin):
    list_display = ['student', 'study_month', 'display_type', 'display_value', 'reason', 'created_at']
    list_filter = [
        ('type', ChoicesDropdownFilter),
        ('study_month', ChoicesDropdownFilter),
        ('study_month__group', ChoicesDropdownFilter),
    ]
    search_fields = ['student__full_name', 'reason']
    autocomplete_fields = ['student', 'study_month']
    readonly_fields = ['created_at']

    @display(description="Turi", label={
        'bonus': 'success',
        'penalty': 'danger',
    })
    def display_type(self, obj):
        return obj.type

    @display(description="Qiymat")
    def display_value(self, obj):
        color = '#22c55e' if obj.type == 'bonus' else '#ef4444'
        sign = '+' if obj.type == 'bonus' else ''
        return format_html('<strong style="color:{}">{}{}</strong>', color, sign, obj.value)