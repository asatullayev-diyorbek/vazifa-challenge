from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages

from .models import Lesson, Attendance, Homework, TeamMembership


@staff_member_required
def lesson_attendance_view(request, lesson_id):
    lesson = get_object_or_404(Lesson, pk=lesson_id)
    group = lesson.study_month.group

    memberships = (
        TeamMembership.objects
        .filter(team__group=group, is_active=True)
        .select_related('student', 'team')
        .order_by('team__name', 'student__full_name')
    )

    attendance_map = {
        a.student_id: a
        for a in Attendance.objects.filter(lesson=lesson)
    }

    teams_data = {}
    for m in memberships:
        team = m.team
        if team.id not in teams_data:
            teams_data[team.id] = {'team': team, 'rows': []}
        teams_data[team.id]['rows'].append({
            'student': m.student,
            'attendance': attendance_map.get(m.student_id),
        })

    if request.method == 'POST':
        student_ids = request.POST.getlist('student_ids')
        for sid in student_ids:
            sid = int(sid)
            status = request.POST.get(f'status_{sid}', 'ABSENT')
            late_minutes = int(request.POST.get(f'late_{sid}', 0) or 0)
            bonus = float(request.POST.get(f'bonus_{sid}', 0) or 0)
            penalty = float(request.POST.get(f'penalty_{sid}', 0) or 0)
            comment = request.POST.get(f'comment_{sid}', '')

            att, _ = Attendance.objects.get_or_create(student_id=sid, lesson=lesson)
            att.status = status
            att.late_minutes = late_minutes
            att.bonus = bonus
            att.penalty = penalty
            att.comment = comment
            att.save()

        messages.success(request, f"✅ {len(student_ids)} ta o'quvchi davomati saqlandi.")
        return redirect(request.path)

    att_statuses = [('ON_TIME', '✅ Vaqtida'), ('LATE', '⏰ Kech'), ('ABSENT', '❌ Kelmadi')]
    context = {
        'lesson': lesson,
        'teams_data': list(teams_data.values()),
        'title': f'📋 Davomat — {lesson}',
        'back_url': '/admin/ranking_app/lesson/',
        'mode': 'attendance',
        'att_statuses': att_statuses,
    }
    return render(request, 'ranking_app/lesson_entry.html', context)


@staff_member_required
def lesson_homework_view(request, lesson_id):
    lesson = get_object_or_404(Lesson, pk=lesson_id)
    group = lesson.study_month.group

    memberships = (
        TeamMembership.objects
        .filter(team__group=group, is_active=True)
        .select_related('student', 'team')
        .order_by('team__name', 'student__full_name')
    )

    homework_map = {
        h.student_id: h
        for h in Homework.objects.filter(lesson=lesson)
    }

    teams_data = {}
    for m in memberships:
        team = m.team
        if team.id not in teams_data:
            teams_data[team.id] = {'team': team, 'rows': []}
        teams_data[team.id]['rows'].append({
            'student': m.student,
            'homework': homework_map.get(m.student_id),
        })

    if request.method == 'POST':
        student_ids = request.POST.getlist('student_ids')
        for sid in student_ids:
            sid = int(sid)
            score = float(request.POST.get(f'score_{sid}', 0) or 0)
            bonus = float(request.POST.get(f'bonus_{sid}', 0) or 0)
            penalty = float(request.POST.get(f'penalty_{sid}', 0) or 0)
            comment = request.POST.get(f'comment_{sid}', '')

            hw, _ = Homework.objects.get_or_create(student_id=sid, lesson=lesson)
            hw.score = min(100, max(0, score))
            hw.bonus = bonus
            hw.penalty = penalty
            hw.comment = comment
            hw.save()

        messages.success(request, f"✅ {len(student_ids)} ta o'quvchi vazifasi saqlandi.")
        return redirect(request.path)

    context = {
        'lesson': lesson,
        'teams_data': list(teams_data.values()),
        'title': f'📝 Uyga vazifa — {lesson}',
        'back_url': '/admin/ranking_app/lesson/',
        'mode': 'homework',
    }
    return render(request, 'ranking_app/lesson_entry.html', context)


def ranking_view(request):
    from .models import Group, StudyMonth, Team

    groups = Group.objects.filter(is_active=True)
    selected_group_id = request.GET.get('group')
    selected_month_id = request.GET.get('month')

    selected_group = None
    if selected_group_id:
        selected_group = groups.filter(id=selected_group_id).first()
    if not selected_group and groups.exists():
        selected_group = groups.first()

    months = []
    selected_month = None
    if selected_group:
        months = StudyMonth.objects.filter(group=selected_group).order_by('-start_date')
        if selected_month_id:
            selected_month = months.filter(id=selected_month_id).first()
        if not selected_month:
            selected_month = months.filter(is_active=True, is_closed=False).first()
        if not selected_month and months.exists():
            selected_month = months.first()

    team_rankings = []
    if selected_group and selected_month:
        teams = Team.objects.filter(group=selected_group)
        for team in teams:
            score = team.get_score_for_month(selected_month)
            members = team.get_active_members()
            member_data = []
            for student in members:
                s_score = student.get_score_for_month(selected_month)
                member_data.append({'student': student, 'score': s_score})
            member_data.sort(key=lambda x: x['score']['total'], reverse=True)
            team_rankings.append({'team': team, 'score': score, 'members': member_data})

        team_rankings.sort(key=lambda x: x['score']['total'], reverse=True)

    for i, tr in enumerate(team_rankings):
        tr['rank'] = i + 1

    context = {
        'groups': groups,
        'selected_group': selected_group,
        'months': months,
        'selected_month': selected_month,
        'team_rankings': team_rankings,
        'top3': team_rankings[:3],
    }
    return render(request, 'ranking_app/ranking.html', context)