from django.db.models import Avg, Count, Sum
from django.utils import timezone


def dashboard_callback(request, context):
    """Unfold dashboard uchun ma'lumotlar"""
    from ranking_app.models import Student, Team, Group, StudyMonth, Attendance, Homework, ExtraPoints

    # Faol o'quvchilar soni
    total_students = Student.objects.filter(active=True).count()
    total_teams = Team.objects.count()
    total_groups = Group.objects.filter(is_active=True).count()

    # Faol o'quv oyi
    active_month = StudyMonth.objects.filter(is_active=True, is_closed=False).first()

    top_students = []
    top_teams = []
    recent_attendances = []

    if active_month:
        # Top o'quvchilar
        students = Student.objects.filter(active=True)
        student_scores = []
        for s in students:
            score = s.get_score_for_month(active_month)
            if score['total'] > 0:
                student_scores.append({
                    'student': s,
                    'total': score['total'],
                    'attendance_avg': score['attendance_avg'],
                    'homework_avg': score['homework_avg'],
                })
        top_students = sorted(student_scores, key=lambda x: x['total'], reverse=True)[:5]

        # Top jamoalar
        teams = Team.objects.filter(group=active_month.group)
        team_scores = []
        for t in teams:
            score = t.get_score_for_month(active_month)
            team_scores.append({
                'team': t,
                'total': score['total'],
                'member_count': score['member_count'],
                'color': t.color,
            })
        top_teams = sorted(team_scores, key=lambda x: x['total'], reverse=True)

        # Oxirgi davomat
        recent_attendances = Attendance.objects.filter(
            lesson__study_month=active_month
        ).select_related('student', 'lesson').order_by('-created_at')[:10]

    # KPI kartalar
    kpi_data = [
        {
            "title": "Faol O'quvchilar",
            "metric": str(total_students),
            "footer": "Jami ro'yxatdagi o'quvchilar",
            "icon": "person",
        },
        {
            "title": "Jamoalar",
            "metric": str(total_teams),
            "footer": "Barcha guruhlar bo'yicha",
            "icon": "diversity_3",
        },
        {
            "title": "Guruhlar",
            "metric": str(total_groups),
            "footer": "Faol guruhlar",
            "icon": "groups",
        },
        {
            "title": "Faol Oy",
            "metric": active_month.name if active_month else "—",
            "footer": active_month.group.name if active_month else "Faol oy yo'q",
            "icon": "calendar_month",
        },
    ]

    context.update({
        "kpi_data": kpi_data,
        "top_students": top_students,
        "top_teams": top_teams,
        "recent_attendances": recent_attendances,
        "active_month": active_month,
    })

    return context
