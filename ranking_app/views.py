from django.shortcuts import render
from django.db.models import Avg, Sum, Count

from .models import Group, Team, StudyMonth, Student, Attendance, Homework


def ranking_view(request):
    """Ommaviy ranking sahifasi"""
    groups = Group.objects.filter(is_active=True)
    selected_group_id = request.GET.get('group')
    selected_month_id = request.GET.get('month')

    # Guruh tanlash
    selected_group = None
    if selected_group_id:
        selected_group = groups.filter(id=selected_group_id).first()
    if not selected_group and groups.exists():
        selected_group = groups.first()

    # Oyni tanlash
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

    # Jamoalar ranking
    team_rankings = []
    if selected_group and selected_month:
        teams = Team.objects.filter(group=selected_group)
        for team in teams:
            score = team.get_score_for_month(selected_month)
            members = team.get_active_members()

            member_data = []
            for student in members:
                s_score = student.get_score_for_month(selected_month)
                member_data.append({
                    'student': student,
                    'score': s_score,
                })
            member_data.sort(key=lambda x: x['score']['total'], reverse=True)

            team_rankings.append({
                'team': team,
                'score': score,
                'members': member_data,
            })

        team_rankings.sort(key=lambda x: x['score']['total'], reverse=True)

    # Rank raqamlarini qo'shish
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


def home_redirect(request):
    from django.shortcuts import redirect
    return redirect('/ranking/')
