from django.db import transaction
from django.db.models import Exists, OuterRef
from django.utils import timezone
from django.db.models import Q

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from reviews.models import Report, ReportAppeal, AppealDecision, Review

from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from notifications.services import create_notification, notify_moderators



User = get_user_model()


# when a report is confirmed, confirmed violations increase for the reported account
def get_confirmed_violations(user_id):

    # Count distinct reviews with confirmed reports
    review_violations = (
        Report.objects.filter(
            status="confirmed",
            review__reviewer_id=user_id
        )
        .values("review_id")
        .distinct()
        .count()
    )

    # Count confirmed account reports
    account_violations = (
        Report.objects.filter(
            status="confirmed",
            review__isnull=True,
            reported_user_id=user_id
        )
        .count()
    )

    return review_violations + account_violations



@api_view(["GET"])
@permission_classes([IsAuthenticated])
# Only moderators can access this endpoint. We'd need a moderation page on the front ednd to allow moderators to view and manage reports.
def list_reports(request):

    if request.user.role != "moderator":
        return Response(
            {"detail": "Moderator access required."},
            status=403
        )

    # Filters
    report_status = request.query_params.get("status")
    report_type = request.query_params.get("type")

    if report_status and report_status not in [
        "pending", "confirmed", "denied"
    ]:
        return Response(
            {"detail": "Invalid report status."},
            status=400
        )

    if report_type and report_type not in ["review", "account"]:
        return Response(
            {"detail": "Invalid report type."},
            status=400
        )

    # Pagination
    try:
        limit = int(request.query_params.get("limit", 20))
        skip = int(request.query_params.get("skip", 0))
    except (ValueError, TypeError):
        return Response(
            {"detail": "limit and skip must be integers."},
            status=400
        )

    if limit < 1 or limit > 100 or skip < 0:
        return Response(
            {"detail": "Invalid pagination values."},
            status=400
        )

    # Query reports
    reports = Report.objects.all()

    if report_status:
        reports = reports.filter(status=report_status)

    if report_type == "review":
        reports = reports.filter(review_id__isnull=False)

    elif report_type == "account":
        reports = reports.filter(
            review_id__isnull=True,
            reported_user_id__isnull=False
        )

    # Check whether each report has an appeal
    reports = reports.annotate(
        appeal_used=Exists(
            ReportAppeal.objects.filter(
                report_id=OuterRef("pk")
            )
        )
    )

    reports = reports.order_by("-created_at", "-id")
    reports = reports[skip:skip + limit]

    # Match API specification response
    data = []

    for report in reports:
        is_review = report.review_id is not None

        data.append({
            "id": str(report.id),
            "targetType": "review" if is_review else "account",
            "targetId": str(
                report.review_id
                if is_review
                else report.reported_user_id
            ),
            "reporterId": (
                str(report.reporter_id)
                if report.reporter_id is not None
                else None
            ),
            "reason": report.reason,
            "status": report.status,
            "moderatorId": (
                str(report.moderator_id)
                if report.moderator_id is not None
                else None
            ),
            "moderatorReasoning": report.moderator_reasoning,
            "resolvedAt": report.resolved_at,
            "createdAt": report.created_at,
            "appealUsed": report.appeal_used
        })

    return Response(data, status=200)




@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_report_details(request, report_id):

    # Only moderators can access report details
    if request.user.role != "moderator":
        return Response(
            {"detail": "Moderator access required."},
            status=403
        )

    # Find the report
    try:
        report = Report.objects.get(id=report_id)
    except Report.DoesNotExist:
        return Response(
            {"detail": "Report not found."},
            status=404
        )

    # Check whether the report has an appeal
    appeal_used = ReportAppeal.objects.filter(
        report_id=report.id
    ).exists()

    # Get the reported review details, if applicable
    review_data = None

    if report.review_id is not None:
        from reviews.models import Review

        try:
            review = Review.objects.get(id=report.review_id)

            review_data = {
                "id": str(review.id),
                "reviewerId": (
                    str(review.reviewer_id)
                    if review.reviewer_id is not None
                    else None
                ),
                "revieweeId": str(review.reviewee_id),
                "rating": review.rating,
                "keywords": review.keywords,
                "message": review.message,
                "edited": review.edited,
                "createdAt": review.created_at,
                "updatedAt": review.updated_at,
                "deletedAt": review.deleted_at
            }

        except Review.DoesNotExist:
            pass

    # Match API specification response
    data = {
        "id": str(report.id),
        "targetType": (
            "review" if report.review_id is not None else "account"
        ),
        "targetId": str(
            report.review_id
            if report.review_id is not None
            else report.reported_user_id
        ),
        "reporterId": (
            str(report.reporter_id)
            if report.reporter_id is not None
            else None
        ),
        "reason": report.reason,
        "status": report.status,
        "moderatorId": (
            str(report.moderator_id)
            if report.moderator_id is not None
            else None
        ),
        "moderatorReasoning": report.moderator_reasoning,
        "resolvedAt": report.resolved_at,
        "createdAt": report.created_at,
        "appealUsed": appeal_used,
        "review": review_data
    }

    return Response(data, status=200)




@api_view(["POST"])
@permission_classes([IsAuthenticated])
def confirm_report(request, report_id):

    # Only moderators can confirm reports
    if request.user.role != "moderator":
        return Response(
            {"detail": "Moderator access required."},
            status=403
        )

    # Validate moderator reasoning
    reasoning = request.data.get("reasoning")

    if not isinstance(reasoning, str) or not reasoning.strip():
        return Response(
            {"detail": "Moderator reasoning is required."},
            status=400
        )

    reasoning = reasoning.strip()

    # Confirm the report and update the review together
    with transaction.atomic():

        # Lock the report to prevent simultaneous decisions
        try:
            report = Report.objects.select_for_update().get(
                id=report_id
            )
        except Report.DoesNotExist:
            return Response(
                {"detail": "Report not found."},
                status=404
            )

        # Prevent moderators from resolving their own reports
        if report.reporter_id == request.user.id:
            return Response(
                {"detail": "You cannot moderate your own report."},
                status=403
            )

        # A report can only be resolved once
        if report.status != "pending":
            return Response(
                {"detail": "Report has already been resolved."},
                status=409
            )

        # For review reports, remove the reported review
        if report.review_id is not None:

            # Soft-delete the review rather than permanently removing it
            Review.objects.filter(
                id=report.review_id,
                deleted_at__isnull=True
            ).update(
                deleted_at=timezone.now()
            )

        # Save the moderator's decision
        report.status = "confirmed"
        report.moderator_id = request.user.id
        report.moderator_reasoning = reasoning
        report.resolved_at = timezone.now()

        report.save(
            update_fields=[
                "status",
                "moderator",
                "moderator_reasoning",
                "resolved_at"
            ]
        )
        
        # Notify the person who submitted the report
        create_notification(
            user_id=report.reporter_id,
            notification_type="report_confirmed",
            message=f"Your report #{report.id} has been confirmed.",
            report_id=report.id
        )

        # Notify the user whose review or account was reported
        if report.review_id is not None:
            affected_user_id = Review.objects.filter(
                id=report.review_id
            ).values_list("reviewer_id", flat=True).first()
        else:
            affected_user_id = report.reported_user_id

        # Avoid sending the same user two notifications for one decision
        if affected_user_id is not None and affected_user_id != report.reporter_id:
            create_notification(
                user_id=affected_user_id,
                notification_type="report_confirmed",
                message=f"Report #{report.id} against your review or account was confirmed.",
                report_id=report.id
            )

        # Check whether an appeal has already been used
        appeal_used = ReportAppeal.objects.filter(
            report_id=report.id
        ).exists()

    # Return the confirmed report
    is_review = report.review_id is not None
    
    return Response(
        {
            "id": str(report.id),
            "targetType": "review" if is_review else "account",
            "targetId": str(
                report.review_id
                if is_review
                else report.reported_user_id
            ),
            "reporterId": (
                str(report.reporter_id)
                if report.reporter_id is not None
                else None
            ),
            "reason": report.reason,
            "status": report.status,
            "moderatorId": str(report.moderator_id),
            "moderatorReasoning": report.moderator_reasoning,
            "resolvedAt": report.resolved_at,
            "createdAt": report.created_at,
            "appealUsed": appeal_used
        },
        status=200
    )



@api_view(["POST"])
@permission_classes([IsAuthenticated])
def deny_report(request, report_id):

    # Only moderators can deny reports
    if request.user.role != "moderator":
        return Response(
            {"detail": "Moderator access required."},
            status=403
        )

    # Validate moderator reasoning
    reasoning = request.data.get("reasoning")

    if not isinstance(reasoning, str) or not reasoning.strip():
        return Response(
            {"detail": "Moderator reasoning is required."},
            status=400
        )

    reasoning = reasoning.strip()

    # Deny the report and save the moderator's decision
    with transaction.atomic():

        # Lock the report to prevent simultaneous decisions
        try:
            report = Report.objects.select_for_update().get(
                id=report_id
            )
        except Report.DoesNotExist:
            return Response(
                {"detail": "Report not found."},
                status=404
            )

        # Prevent moderators from resolving their own reports
        if report.reporter_id == request.user.id:
            return Response(
                {"detail": "You cannot moderate your own report."},
                status=403
            )

        # A report can only be resolved once
        if report.status != "pending":
            return Response(
                {"detail": "Report has already been resolved."},
                status=409
            )

        # Save the moderator's decision
        report.status = "denied"
        report.moderator_id = request.user.id
        report.moderator_reasoning = reasoning
        report.resolved_at = timezone.now()

        report.save(
            update_fields=[
                "status",
                "moderator",
                "moderator_reasoning",
                "resolved_at"
            ]
        )
        create_notification(
        user_id=report.reporter_id,
        notification_type="report_denied",
        message=f"Your report #{report.id} was denied.",
        report_id=report.id
        )
        
        

        # Check whether the report has an appeal
        appeal_used = ReportAppeal.objects.filter(
            report_id=report.id
        ).exists()

    # Return the denied report
    is_review = report.review_id is not None

    return Response(
        {
            "id": str(report.id),
            "targetType": "review" if is_review else "account",
            "targetId": str(
                report.review_id
                if is_review
                else report.reported_user_id
            ),
            "reporterId": (
                str(report.reporter_id)
                if report.reporter_id is not None
                else None
            ),
            "reason": report.reason,
            "status": report.status,
            "moderatorId": str(report.moderator_id),
            "moderatorReasoning": report.moderator_reasoning,
            "resolvedAt": report.resolved_at,
            "createdAt": report.created_at,
            "appealUsed": appeal_used
        },
        status=200
    )



@api_view(["POST"])
@permission_classes([IsAuthenticated])
def appeal_report(request, report_id):

    # Validate the appeal message
    # Can appeal once, and only if the report was confirmed. The appeal is only valid for the affected user (the reviewer or the reported user).
    message = request.data.get("message")

    if not isinstance(message, str) or not message.strip():
        return Response(
            {"detail": "An appeal message is required."},
            status=400
        )

    message = message.strip()

    # Create the appeal safely
    with transaction.atomic():

        # Lock the report to prevent simultaneous appeal submissions
        try:
            report = Report.objects.select_for_update().get(
                id=report_id
            )
        except Report.DoesNotExist:
            return Response(
                {"detail": "Report not found."},
                status=404
            )

        # Only confirmed reports can be appealed
        if report.status != "confirmed":
            return Response(
                {"detail": "Only confirmed reports can be appealed."},
                status=409
            )

        # Check whether the authenticated user is affected
        if report.review_id is not None:
            try:
                review = Review.objects.get(id=report.review_id)
            except Review.DoesNotExist:
                return Response(
                    {"detail": "Reported review not found."},
                    status=404
                )

            affected_user_id = review.reviewer_id

        else:
            affected_user_id = report.reported_user_id

        if affected_user_id is None or affected_user_id != request.user.id:
            return Response(
                {"detail": "You are not authorized to appeal this report."},
                status=403
            )

        # A report can only be appealed once
        if ReportAppeal.objects.filter(report_id=report.id).exists():
            return Response(
                {"detail": "This report has already been appealed."},
                status=409
            )

        # Save the appeal
        appeal = ReportAppeal.objects.create(
            report_id=report.id,
            appellant_id=request.user.id,
            message=message
        )

        # Notify active moderators about the new appeal
        notify_moderators(
            notification_type="appeal_submitted",
            message=f"A new appeal for report #{report.id} requires review.",
            report_id=report.id
        )

    return Response(
        {
            "id": str(appeal.id),
            "reportId": str(appeal.report_id),
            "appellantId": str(appeal.appellant_id),
            "message": appeal.message,
            "createdAt": appeal.created_at
        },
        status=201
    )



@api_view(["POST"])
@permission_classes([IsAuthenticated])
def ban_user(request, user_id):

    # Only moderators can ban users
    if request.user.role != "moderator":
        return Response(
            {"detail": "Moderator access required."},
            status=403
        )

    # Validate ban reason
    reason = request.data.get("reason")

    if not isinstance(reason, str) or not reason.strip():
        return Response(
            {"detail": "A ban reason is required."},
            status=400
        )

    reason = reason.strip()

    # Ban the user safely
    with transaction.atomic():

        try:
            user = User.objects.select_for_update().get(
                id=user_id
            )
        except User.DoesNotExist:
            return Response(
                {"detail": "User not found."},
                status=404
            )

        # Prevent moderators from banning themselves
        if user.id == request.user.id:
            return Response(
                {"detail": "You cannot ban yourself."},
                status=403
            )

        # Protect other moderators from being banned
        if user.role == "moderator":
            return Response(
                {"detail": "You cannot ban another moderator."},
                status=403
            )

        # Prevent duplicate bans
        if user.status == "banned":
            return Response(
                {"detail": "This user is already banned."},
                status=409
            )

        # Save the ban
        user.status = "banned"
        user.ban_reason = reason

        user.save(
            update_fields=["status", "ban_reason"]
        )
        
        create_notification(
            user_id=user.id,
            notification_type="user_banned",
            message=f"Your account has been banned. Reason: {reason}"
        )
        
        Token.objects.filter(user=user).delete()

    return Response(
        {
            "id": str(user.id),
            "status": user.status,
            "banReason": user.ban_reason,
            "confirmedViolations": get_confirmed_violations(user.id)
        },
        status=200
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def unban_user(request, user_id):

    # Only moderators can unban users
    if request.user.role != "moderator":
        return Response(
            {"detail": "Moderator access required."},
            status=403
        )

    # Unban the user safely
    with transaction.atomic():

        try:
            user = User.objects.select_for_update().get(
                id=user_id
            )
        except User.DoesNotExist:
            return Response(
                {"detail": "User not found."},
                status=404
            )

        # Only banned users can be unbanned
        if user.status != "banned":
            return Response(
                {"detail": "This user is not banned."},
                status=409
            )

        # Restore the account
        user.status = "active"
        user.ban_reason = None

        user.save(
            update_fields=["status", "ban_reason"]
        )
        
        create_notification(
            user_id=user.id,
            notification_type="user_unbanned",
            message="Your account has been unbanned. You can now log in again."
        )

    return Response(
        {
            "id": str(user.id),
            "status": user.status,
            "banReason": user.ban_reason
        },
        status=200
    )


# Appeal management. The SQL schema update must be applied before these endpoints are used.
def _appeal_json(appeal):
    return {
        "id": str(appeal.id), "reportId": str(appeal.report_id),
        "appellantId": str(appeal.appellant_id) if appeal.appellant_id else None,
        "message": appeal.message, "status": appeal.status,
        "createdAt": appeal.created_at,
        "reviewedBy": str(appeal.reviewed_by_id) if appeal.reviewed_by_id else None,
        "decisionReasoning": appeal.decision_reasoning,
        "reviewedAt": appeal.reviewed_at,
    }


def _moderator_allowed(request):
    return request.user.role == "moderator" and request.user.status == "active"


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_appeals(request):
    if not _moderator_allowed(request):
        return Response({"detail": "Moderator access required."}, status=403)
    state = request.query_params.get("status")
    if state and state not in ("pending", "approved", "rejected"):
        return Response({"detail": "Invalid appeal status."}, status=400)
    try:
        limit = int(request.query_params.get("limit", "50"))
        offset = int(request.query_params.get("offset", "0"))
    except (TypeError, ValueError):
        return Response({"detail": "Invalid pagination parameters."}, status=400)
    if not 1 <= limit <= 100 or offset < 0:
        return Response({"detail": "Invalid pagination parameters."}, status=400)
    qs = ReportAppeal.objects.all().order_by("-created_at", "-id")
    if state:
        qs = qs.filter(status=state)
    return Response({"count": qs.count(), "results": [_appeal_json(a) for a in qs[offset:offset+limit]]})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def appeal_details(request, appeal_id):
    if not _moderator_allowed(request):
        return Response({"detail": "Moderator access required."}, status=403)
    try:
        appeal = ReportAppeal.objects.get(pk=appeal_id)
    except ReportAppeal.DoesNotExist:
        return Response({"detail": "Appeal not found."}, status=404)
    return Response(_appeal_json(appeal))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def appeal_history(request, appeal_id):
    if not _moderator_allowed(request):
        return Response({"detail": "Moderator access required."}, status=403)
    if not ReportAppeal.objects.filter(pk=appeal_id).exists():
        return Response({"detail": "Appeal not found."}, status=404)
    decisions = AppealDecision.objects.filter(appeal_id=appeal_id).order_by("created_at", "id")
    return Response([{
        "id": str(d.id), "appealId": str(d.appeal_id),
        "moderatorId": str(d.moderator_id) if d.moderator_id else None,
        "decision": d.decision, "reasoning": d.reasoning, "createdAt": d.created_at,
    } for d in decisions])


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_appeals(request):
    appeals = ReportAppeal.objects.filter(appellant_id=request.user.id).order_by("-created_at", "-id")[:100]
    return Response([_appeal_json(a) for a in appeals])


def _decide_appeal(request, appeal_id, decision):
    if not _moderator_allowed(request):
        return Response({"detail": "Moderator access required."}, status=403)
    reasoning = request.data.get("reasoning")
    if not isinstance(reasoning, str) or not reasoning.strip():
        return Response({"detail": "Moderator reasoning is required."}, status=400)
    reasoning = reasoning.strip()
    with transaction.atomic():
        try:
            appeal = ReportAppeal.objects.select_for_update().get(pk=appeal_id)
        except ReportAppeal.DoesNotExist:
            return Response({"detail": "Appeal not found."}, status=404)
        if appeal.status != "pending":
            return Response({"detail": "Appeal has already been decided."}, status=409)
        if appeal.appellant_id == request.user.id:
            return Response({"detail": "You cannot decide your own appeal."}, status=403)
        # Lock the parent report to coordinate with other moderation operations.
        report = Report.objects.select_for_update().get(pk=appeal.report_id)
        if report.status != "confirmed":
            return Response({"detail": "Original report is no longer confirmed."}, status=409)
        appeal.status = decision
        appeal.reviewed_by_id = request.user.id
        appeal.decision_reasoning = reasoning
        appeal.reviewed_at = timezone.now()
        appeal.save(update_fields=["status", "reviewed_by", "decision_reasoning", "reviewed_at"])
        AppealDecision.objects.create(appeal_id=appeal.id, moderator_id=request.user.id,
                                      decision=decision, reasoning=reasoning)
        if appeal.appellant_id is not None:
            create_notification(
                user_id=appeal.appellant_id,
                notification_type="appeal_" + decision,
                message=f"Your appeal for report #{appeal.report_id} was {decision}. Reason: {reasoning}",
                report_id=appeal.report_id,
            )
    return Response(_appeal_json(appeal))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def approve_appeal(request, appeal_id):
    return _decide_appeal(request, appeal_id, "approved")


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def reject_appeal(request, appeal_id):
    return _decide_appeal(request, appeal_id, "rejected")



@api_view(["GET"])
@permission_classes([IsAuthenticated])
def moderation_users(request):

    if not _moderator_allowed(request):
        return Response({"detail": "Moderator access required."}, status=403)

    # Filters
    user_status = request.query_params.get("status", "all")
    if user_status not in ("all", "active", "banned"):
        return Response({"detail": "Invalid status."}, status=400)

    # Pagination
    try:
        limit = int(request.query_params.get("limit", 50))
        skip = int(request.query_params.get("skip", 0))
    except (TypeError, ValueError):
        return Response({"detail": "limit and skip must be integers."}, status=400)

    if not 1 <= limit <= 100 or skip < 0:
        return Response({"detail": "Invalid pagination values."}, status=400)

    users = User.objects.all()

    if user_status != "all":
        users = users.filter(status=user_status)

    search = request.query_params.get("search", "").strip()
    if search:
        users = users.filter(
            Q(username__icontains=search)
            | Q(first_name__icontains=search)
            | Q(last_name__icontains=search)
            | Q(email__icontains=search)
        )

    total = users.count()

    # banned users first, then alphabetical
    users = users.order_by("-status", "username", "id")[skip:skip + limit]

    results = [
        {
            "id": str(u.id),
            "firstName": u.first_name,
            "lastName": u.last_name,
            "username": u.username,
            "email": u.email,
            "role": u.role,
            "status": u.status,
            "banReason": u.ban_reason,
            "confirmedViolations": get_confirmed_violations(u.id),
        }
        for u in users
    ]

    return Response({"count": total, "results": results}, status=200)
